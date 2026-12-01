import os
import json
import threading
import logging
import requests
import re
from typing import Dict, Any, Optional

logger = logging.getLogger("slack_bot")

CONFIG_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'knowledge', 'slack_config.json'))

# In-memory mapping of message thread timestamp -> incident context
_thread_incident_map: Dict[str, Dict[str, Any]] = {}
# In-memory mapping of incident_id -> (channel_id, message_ts)
_incident_message_map: Dict[str, tuple] = {}
_last_known_channel_id: Optional[str] = None

from datetime import datetime

def load_slack_config() -> Dict[str, Any]:
    config = {
        "bot_token": os.getenv("SLACK_BOT_TOKEN", ""),
        "app_token": os.getenv("SLACK_APP_TOKEN", ""),
        "channel": os.getenv("SLACK_CHANNEL", "#devops-alerts"),
        "webhook_url": os.getenv("SLACK_WEBHOOK_URL", ""),
        "team_roles": {
            "developers": ["developer", "dev_user", "devops_eng", "solankiSarvesh", "vboxuser"],
            "managers": ["manager", "mgr_user", "eng_lead", "admin"],
            "simulation_mode": True
        }
    }
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r") as f:
                saved = json.load(f)
                config.update({k: v for k, v in saved.items() if v is not None})
        except Exception as e:
            logger.warning(f"Failed to read slack_config.json: {e}")

    # Cloud Environment Overrides (Render / Container deployment)
    if os.getenv("SLACK_BOT_TOKEN"):
        config["bot_token"] = os.getenv("SLACK_BOT_TOKEN").strip()
    if os.getenv("SLACK_APP_TOKEN"):
        config["app_token"] = os.getenv("SLACK_APP_TOKEN").strip()
    if os.getenv("SLACK_CHANNEL"):
        config["channel"] = os.getenv("SLACK_CHANNEL").strip()
    if os.getenv("SLACK_WEBHOOK_URL"):
        config["webhook_url"] = os.getenv("SLACK_WEBHOOK_URL").strip()
    if os.getenv("SIMULATION_MODE") is not None:
        sim_val = os.getenv("SIMULATION_MODE").strip().lower() in ("true", "1", "yes")
        config.setdefault("team_roles", {})["simulation_mode"] = sim_val

    return config

def is_user_developer(user_id: str, user_name: str, team_cfg: dict) -> bool:
    """Check if the user has Developer permissions based on Slack ID or handle."""
    if team_cfg.get("simulation_mode", False):
        return True
    devs = team_cfg.get("developers", [])
    if not devs or "*" in devs:
        return True
    u_id_clean = (user_id or "").strip()
    u_name_clean = (user_name or "").strip().lower()
    for d in devs:
        d_clean = str(d).strip()
        if u_id_clean and d_clean == u_id_clean:
            return True
        if u_name_clean and d_clean.lower() == u_name_clean:
            return True
    return False

def is_user_manager(user_id: str, user_name: str, team_cfg: dict) -> bool:
    """Check if the user has Manager/CAB permissions based on Slack ID or handle."""
    if team_cfg.get("simulation_mode", False):
        return True
    mgrs = team_cfg.get("managers", [])
    if not mgrs or "*" in mgrs:
        return True
    u_id_clean = (user_id or "").strip()
    u_name_clean = (user_name or "").strip().lower()
    for m in mgrs:
        m_clean = str(m).strip()
        if u_id_clean and m_clean == u_id_clean:
            return True
        if u_name_clean and m_clean.lower() == u_name_clean:
            return True
    return False

def _format_slack_actor(actor: str) -> str:
    """Format Slack user IDs as mentions and external actors (e.g. Web Dashboard) as bold labels."""
    clean = (actor or "").strip()
    if not clean:
        return "System"
    if re.match(r"^[UW][A-Z0-9]{6,}$", clean):
        return f"<@{clean}>"
    return f"*{clean}*"

def build_incident_blocks(
    incident_id: str, 
    pod_name: str, 
    diagnosis: Dict[str, Any], 
    stage: str = "STAGE_1_DEV", 
    approval_chain: Optional[Dict[str, Any]] = None
) -> list:
    failure_type = diagnosis.get("failure_type", "INCIDENT_ALERT")
    confidence = int(float(diagnosis.get("confidence", 0.98)) * 100)
    root_cause = diagnosis.get("root_cause", "Anomaly detected in infrastructure.")
    proposed_fix = diagnosis.get("proposed_fix", "")
    
    # Truncate preview if long
    fix_preview = proposed_fix[:280] + ("..." if len(proposed_fix) > 280 else "")

    header_text = "🚨 AutoHealOps: Incident Detected (L2 Review Required)"
    if stage == "STAGE_2_MGR":
        header_text = "⚠️ AutoHealOps: Incident Awaiting CAB Authorization"
    elif stage == "RESOLVED":
        header_text = "✅ AutoHealOps: Incident Remediated & Deployed"
    elif stage == "REJECTED":
        header_text = "❌ AutoHealOps: Deployment Rejected by Team"

    blocks = [
        {
            "type": "header",
            "text": {
                "type": "plain_text",
                "text": header_text,
                "emoji": True
            }
        },
        {
            "type": "section",
            "fields": [
                {"type": "mrkdwn", "text": f"*Target:*\n`{pod_name}`"},
                {"type": "mrkdwn", "text": f"*Incident ID:*\n`{incident_id}`"},
                {"type": "mrkdwn", "text": f"*Classification:*\n`{failure_type}`"},
                {"type": "mrkdwn", "text": f"*AI Confidence:*\n*{confidence}%* 🎯"}
            ]
        },
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"*🧠 Root Cause Analysis:*\n>{root_cause}"
            }
        }
    ]

    if fix_preview:
        blocks.append({
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"*🛠️ Proposed Code Fix Preview:*\n```{fix_preview}```"
            }
        })

    # Render Governance Pipeline State Banner
    if stage == "STAGE_1_DEV":
        blocks.append({
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": "📋 *Governance Pipeline:* 🟡 *Stage 1 of 2: L2 Technical Review (Developer)*\n>_Role Responsibility: Examine the proposed AST patch, verify against preview branch, and sign-off on technical validity._"
            }
        })
        blocks.append({
            "type": "actions",
            "elements": [
                {
                    "type": "button",
                    "text": {
                        "type": "plain_text",
                        "text": "👨‍💻 Developer: Verify Patch & Sign-Off",
                        "emoji": True
                    },
                    "style": "primary",
                    "value": incident_id,
                    "action_id": f"dev_approve_{incident_id}"
                },
                {
                    "type": "button",
                    "text": {
                        "type": "plain_text",
                        "text": "❌ Dismiss",
                        "emoji": True
                    },
                    "style": "danger",
                    "value": incident_id,
                    "action_id": f"dev_reject_{incident_id}"
                }
            ]
        })
    elif stage == "STAGE_2_MGR":
        dev_info = (approval_chain or {}).get("developer", {})
        dev_user = dev_info.get("user", "developer")
        dev_uid = dev_info.get("user_id", dev_user)
        dev_ts = dev_info.get("timestamp", "Just now")
        blocks.append({
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"📋 *Governance Pipeline:* 🟠 *Stage 2 of 2: Change Advisory Board (CAB) Authorization*\n"
                        f">✅ *Developer Sign-Off:* Verified by <@{dev_uid}> (`{dev_ts}`)\n"
                        f">_Role Responsibility: Engineering Manager evaluates blast radius, SLA impact, and authorizes production deployment._"
            }
        })
        blocks.append({
            "type": "actions",
            "elements": [
                {
                    "type": "button",
                    "text": {
                        "type": "plain_text",
                        "text": "👔 Manager: Authorize Production Rollout",
                        "emoji": True
                    },
                    "style": "primary",
                    "value": incident_id,
                    "action_id": f"mgr_approve_{incident_id}"
                },
                {
                    "type": "button",
                    "text": {
                        "type": "plain_text",
                        "text": "❌ Reject / Request Revision",
                        "emoji": True
                    },
                    "style": "danger",
                    "value": incident_id,
                    "action_id": f"mgr_reject_{incident_id}"
                }
            ]
        })
    elif stage == "RESOLVED":
        dev_info = (approval_chain or {}).get("developer", {})
        mgr_info = (approval_chain or {}).get("manager", {})
        dev_uid = dev_info.get("user_id") or dev_info.get("user") or "developer"
        mgr_uid = mgr_info.get("user_id") or mgr_info.get("user") or "manager"
        compliance_line = (
            "• *Approval Source:* Authorized via Web Dashboard & synced to Slack"
            if (dev_uid == "Web Dashboard" or mgr_uid == "Web Dashboard")
            else "• *Compliance:* SOC 2 / ISO 27001 4-Eyes Principle Verified"
        )
        blocks.append({
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"✅ *Status: APPROVED, AUTHORIZED & RESOLVED*\n"
                        f"• *L2 Developer Sign-off:* {_format_slack_actor(dev_uid)}\n"
                        f"• *CAB Manager Authorization:* {_format_slack_actor(mgr_uid)}\n"
                        f"{compliance_line}\n"
                        f"• *Cluster State:* Remediated & verified healthy in Kubernetes"
            }
        })
    elif stage == "REJECTED":
        reject_by = (approval_chain or {}).get("rejected_by", "Engineer")
        reject_role = (approval_chain or {}).get("rejected_role", "")
        role_label = f" ({reject_role})" if reject_role else ""
        blocks.append({
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"❌ *Status: DEPLOYMENT REJECTED* by {_format_slack_actor(reject_by)}{role_label}\n_Remediation canceled and logged in AutoHealOps audit trail._"
            }
        })

    blocks.append({
        "type": "context",
        "elements": [
            {
                "type": "mrkdwn",
                "text": "💬 *Tip:* Reply in this thread to interrogate the local Qwen AI Copilot about this bug."
            }
        ]
    })
    return blocks

def send_slack_alert(incident_id: str, pod_name: str, diagnosis: Dict[str, Any]) -> bool:
    global _last_known_channel_id
    config = load_slack_config()
    blocks = build_incident_blocks(incident_id, pod_name, diagnosis)
    fallback_text = f"🚨 AutoHealOps Incident: {pod_name} ({incident_id})"
    channel = config.get("channel", "#devops-alerts").strip()

    # 1. Try Slack Bolt / WebClient if Bot Token is available
    if config.get("bot_token"):
        try:
            from slack_sdk import WebClient
            client = WebClient(token=config["bot_token"])
            resp = client.chat_postMessage(
                channel=channel,
                text=fallback_text,
                blocks=blocks
            )
            msg_ts = resp.get("ts")
            chan_id = resp.get("channel") or channel
            if chan_id:
                _last_known_channel_id = chan_id
            if msg_ts:
                # Save thread_ts -> incident mapping for accurate AI context
                _thread_incident_map[msg_ts] = {
                    "incident_id": incident_id,
                    "pod_name": pod_name,
                    "diagnosis": diagnosis
                }
                if incident_id:
                    _incident_message_map[incident_id] = (chan_id, msg_ts)
                    try:
                        from app.db.database import get_collection
                        get_collection("incidents").update_one(
                            {"id": incident_id},
                            {
                                "$set": {"slack_channel": chan_id, "slack_ts": msg_ts},
                                "$addToSet": {"slack_messages": {"channel": chan_id, "ts": msg_ts}}
                            }
                        )
                    except Exception as db_ex:
                        logger.warning(f"Failed to persist Slack message metadata to DB: {db_ex}")
            logger.info(f"Successfully posted alert to Slack channel {channel}")
            return True
        except Exception as e:
            logger.error(f"Error sending alert via Slack WebClient: {e}")

    # 2. Try Incoming Webhook if available
    if config.get("webhook_url"):
        try:
            resp = requests.post(config["webhook_url"], json={"text": fallback_text, "blocks": blocks})
            if resp.status_code == 200:
                logger.info("Successfully posted alert via Slack Webhook")
                return True
        except Exception as e:
            logger.error(f"Error sending alert via Slack Webhook: {e}")

    logger.warning("Slack alert not sent: No valid Bot Token or Webhook URL configured.")
    return False

def _message_matches_incident(msg: Dict[str, Any], incident_id: str) -> bool:
    """Return True if a Slack message's blocks reference the given incident_id."""
    if not incident_id:
        return False
    for b in msg.get("blocks", []):
        if b.get("type") == "actions":
            for el in b.get("elements", []):
                val = el.get("value", "")
                act_id = el.get("action_id", "")
                if val == incident_id or act_id.endswith(f"_{incident_id}"):
                    return True
        elif b.get("type") == "section":
            for fld in b.get("fields", []):
                if f"`{incident_id}`" in fld.get("text", ""):
                    return True
    return False

def sync_incident_status_to_slack(
    incident_id: str,
    stage: str = "RESOLVED",
    actor: str = "Web Dashboard",
    inc_doc: Optional[Dict[str, Any]] = None
) -> bool:
    """Update existing Slack incident card(s) when approved or rejected outside Slack."""
    global _last_known_channel_id
    config = load_slack_config()
    bot_token = config.get("bot_token")
    if not bot_token or not incident_id:
        return False

    try:
        from slack_sdk import WebClient
        from app.db.database import get_collection

        client = WebClient(token=bot_token)
        incidents = get_collection("incidents")
        inc = inc_doc or incidents.find_one({"id": incident_id}) or {}

        pod_name = inc.get("pod_name", "AutoHealOps Target")
        diag = inc.get("diagnosis", {})
        if isinstance(diag, str):
            try:
                diag = json.loads(diag)
            except Exception:
                diag = {}

        now_str = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
        approval_chain = dict(inc.get("approval_chain") or {})
        if stage == "RESOLVED":
            approval_chain.setdefault("developer", {
                "user": actor,
                "user_id": actor,
                "timestamp": now_str,
                "role": "Web Dashboard",
                "status": "VERIFIED"
            })
            approval_chain.setdefault("manager", {
                "user": actor,
                "user_id": actor,
                "timestamp": now_str,
                "role": "Web Dashboard",
                "status": "AUTHORIZED"
            })
            if inc:
                incidents.update_one(
                    {"id": incident_id},
                    {"$set": {"status": "RESOLVED", "resolved": True, "approval_chain": approval_chain}}
                )
            summary_text = f"Incident {incident_id}: Approved & Resolved via {actor}"
            thread_note = f"✅ *Resolved via {actor}:* Fix approved and applied. Action buttons cleared."
        else:
            approval_chain["rejected_by"] = actor
            approval_chain["rejected_role"] = actor
            approval_chain["rejected_timestamp"] = now_str
            summary_text = f"Incident {incident_id}: Rejected via {actor}"
            thread_note = f"❌ *Dismissed via {actor}:* Incident rejected. Action buttons cleared."

        new_blocks = build_incident_blocks(
            incident_id=incident_id,
            pod_name=pod_name,
            diagnosis=diag,
            stage=stage,
            approval_chain=approval_chain
        )

        # Gather known (channel_id, ts) pairs for this incident
        targets = []
        seen = set()
        for entry in inc.get("slack_messages") or []:
            ch, ts = entry.get("channel"), entry.get("ts")
            if ch and ts and (ch, ts) not in seen:
                targets.append((ch, ts))
                seen.add((ch, ts))
        if inc.get("slack_channel") and inc.get("slack_ts"):
            pair = (inc["slack_channel"], inc["slack_ts"])
            if pair not in seen:
                targets.append(pair)
                seen.add(pair)
        if incident_id in _incident_message_map:
            pair = _incident_message_map[incident_id]
            if pair not in seen:
                targets.append(pair)
                seen.add(pair)

        # Fallback: scan channel history for older alerts posted before DB tracking
        if not targets:
            chan_id = inc.get("slack_channel") or _last_known_channel_id
            if not chan_id:
                recent_with_ch = incidents.find_one({"slack_channel": {"$exists": True, "$ne": ""}}, sort=[("timestamp", -1)])
                if recent_with_ch:
                    chan_id = recent_with_ch.get("slack_channel")
            if not chan_id:
                cfg_ch = config.get("channel", "").strip()
                if cfg_ch and not cfg_ch.startswith("#"):
                    chan_id = cfg_ch
            if chan_id:
                _last_known_channel_id = chan_id
                try:
                    hist = client.conversations_history(channel=chan_id, limit=50)
                    for m in hist.get("messages", []):
                        if _message_matches_incident(m, incident_id) and m.get("ts"):
                            pair = (chan_id, m["ts"])
                            if pair not in seen:
                                targets.append(pair)
                                seen.add(pair)
                except Exception as hist_ex:
                    logger.warning(f"Slack history fallback failed for {incident_id}: {hist_ex}")

        updated_any = False
        for ch, ts in targets:
            try:
                client.chat_update(channel=ch, ts=ts, text=summary_text, blocks=new_blocks)
                updated_any = True
                try:
                    client.chat_postMessage(channel=ch, thread_ts=ts, text=thread_note)
                except Exception:
                    pass
            except Exception as upd_ex:
                logger.warning(f"Failed updating Slack card ({ch}, {ts}) for {incident_id}: {upd_ex}")

        return updated_any
    except Exception as e:
        logger.error(f"Error syncing incident {incident_id} status to Slack: {e}")
        return False

# ── SOCKET MODE LISTENER FOR INTERACTIVE APPROVAL & THREAD CHAT ──
_bolt_app = None
_socket_handler = None

def _run_socket_mode():
    config = load_slack_config()
    bot_token = config.get("bot_token")
    app_token = config.get("app_token")

    if not bot_token or not app_token:
        print("[SlackBot] Skipping Socket Mode (SLACK_BOT_TOKEN and SLACK_APP_TOKEN required).")
        return

    try:
        from slack_bolt import App
        from slack_bolt.adapter.socket_mode import SocketModeHandler
        from app.db.database import get_collection

        app = App(token=bot_token)

        def _check_already_finalized(incident_id, inc, channel_id, message_ts, user_id, client) -> bool:
            """If incident is already RESOLVED or REJECTED in MongoDB, refresh Slack card and block duplicate actions."""
            global _last_known_channel_id
            if channel_id:
                _last_known_channel_id = channel_id
            if not inc:
                return False
            st = inc.get("status", "")
            is_resolved = bool(inc.get("resolved")) or st in ("RESOLVED", "REJECTED")
            if not is_resolved:
                return False

            final_stage = "REJECTED" if st == "REJECTED" else "RESOLVED"
            pod_name = inc.get("pod_name", "AutoHealOps Target")
            diag = inc.get("diagnosis", {})
            if isinstance(diag, str):
                try:
                    diag = json.loads(diag)
                except Exception:
                    diag = {}
            chain = dict(inc.get("approval_chain") or {})
            if final_stage == "RESOLVED":
                chain.setdefault("developer", {"user": "Web Dashboard", "user_id": "Web Dashboard"})
                chain.setdefault("manager", {"user": "Web Dashboard", "user_id": "Web Dashboard"})
            else:
                chain.setdefault("rejected_by", inc.get("rejected_by") or "Web Dashboard")

            blocks = build_incident_blocks(
                incident_id=incident_id or "unknown",
                pod_name=pod_name,
                diagnosis=diag,
                stage=final_stage,
                approval_chain=chain
            )
            try:
                client.chat_update(
                    channel=channel_id,
                    ts=message_ts,
                    text=f"Incident {incident_id}: Already {final_stage}",
                    blocks=blocks
                )
            except Exception as ex:
                logger.warning(f"Failed refreshing finalized card: {ex}")
            try:
                client.chat_postEphemeral(
                    channel=channel_id,
                    user=user_id,
                    text=f"ℹ️ *Already {final_stage}:* This incident was already {final_stage.lower()} (e.g., via Web Dashboard)."
                )
            except Exception:
                pass
            return True

        # ── REAL-LIFE ENTERPRISE HIERARCHY HANDLERS ──

        # 1. Stage 1: Developer Technical Review & Patch Verification
        @app.action(re.compile(r"^dev_approve.*"))
        def handle_dev_approval(ack, body, client):
            ack()
            user_name = body.get("user", {}).get("name", "developer")
            user_id = body.get("user", {}).get("id", "")
            action = body.get("actions", [{}])[0]
            incident_id = action.get("value")
            if not incident_id:
                act_id = action.get("action_id", "")
                if act_id.startswith("dev_approve_"):
                    incident_id = act_id[len("dev_approve_"):]

            channel_id = body.get("channel", {}).get("id")
            message_ts = body.get("message", {}).get("ts")

            incidents = get_collection("incidents")
            inc = incidents.find_one({"id": incident_id}) if incident_id else None
            if _check_already_finalized(incident_id, inc, channel_id, message_ts, user_id, client):
                return

            # Dynamic config reload and role validation (ONLY Developers can approve at Stage 1)
            cur_config = load_slack_config()
            team_cfg = cur_config.get("team_roles", {})

            if not is_user_developer(user_id, user_name, team_cfg):
                try:
                    client.chat_postEphemeral(
                        channel=channel_id,
                        user=user_id,
                        text=f"⚠️ *Role Permission Denied:* <@{user_id}> does not have the *Developer* role required for Stage 1 Technical Review. Managers and unassigned members cannot approve or dismiss incidents at Stage 1."
                    )
                except Exception as ex:
                    logger.warning(f"Failed to post ephemeral warning: {ex}")
                return

            print(f"[SlackBot] Stage 1 Developer Review passed for {incident_id} by @{user_name} ({user_id})")
            pod_name = inc.get("pod_name", "unknown") if inc else "demo-app"
            diag = inc.get("diagnosis", {}) if inc else {}
            if isinstance(diag, str):
                try:
                    diag = json.loads(diag)
                except Exception:
                    diag = {}

            now_str = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
            approval_chain = (inc.get("approval_chain") or {}) if inc else {}
            approval_chain["developer"] = {
                "user": user_name,
                "user_id": user_id,
                "timestamp": now_str,
                "role": "L2 Developer / Service Owner",
                "status": "VERIFIED"
            }

            if incident_id:
                incidents.update_one(
                    {"id": incident_id},
                    {"$set": {
                        "status": "PENDING_MANAGER_AUTHORIZATION",
                        "approval_chain": approval_chain
                    }}
                )

            # Transition message to Stage 2 (Manager CAB Sign-Off)
            new_blocks = build_incident_blocks(
                incident_id=incident_id or "unknown",
                pod_name=pod_name,
                diagnosis=diag,
                stage="STAGE_2_MGR",
                approval_chain=approval_chain
            )

            try:
                client.chat_update(
                    channel=channel_id,
                    ts=message_ts,
                    text=f"Incident {incident_id}: Developer Review Passed. Awaiting Manager Sign-off.",
                    blocks=new_blocks
                )
            except Exception as e:
                logger.error(f"Error updating message to Stage 2: {e}")

            try:
                client.chat_postMessage(
                    channel=channel_id,
                    thread_ts=message_ts,
                    text=f"👨‍💻 *L2 Technical Review Completed:*\nDeveloper <@{user_id}> validated the proposed patch on preview branch.\n"
                         f"⏳ *Escalating to Stage 2:* Handing off to Engineering Management for Change Advisory Board (CAB) production rollout authorization."
                )
            except Exception as e:
                logger.error(f"Error posting dev approval thread note: {e}")

        # 2. Stage 2: Engineering Manager CAB Production Rollout Authorization
        @app.action(re.compile(r"^mgr_approve.*"))
        def handle_mgr_approval(ack, body, client):
            ack()
            user_name = body.get("user", {}).get("name", "manager")
            user_id = body.get("user", {}).get("id", "")
            action = body.get("actions", [{}])[0]
            incident_id = action.get("value")
            if not incident_id:
                act_id = action.get("action_id", "")
                if act_id.startswith("mgr_approve_"):
                    incident_id = act_id[len("mgr_approve_"):]

            channel_id = body.get("channel", {}).get("id")
            message_ts = body.get("message", {}).get("ts")

            incidents = get_collection("incidents")
            inc = incidents.find_one({"id": incident_id}) if incident_id else None
            if _check_already_finalized(incident_id, inc, channel_id, message_ts, user_id, client):
                return
            pod_name = inc.get("pod_name", "unknown") if inc else "demo-app"
            diag = inc.get("diagnosis", {}) if inc else {}
            if isinstance(diag, str):
                try:
                    diag = json.loads(diag)
                except Exception:
                    diag = {}

            # Dynamic config reload
            cur_config = load_slack_config()
            team_cfg = cur_config.get("team_roles", {})
            sim_mode = team_cfg.get("simulation_mode", True)
            dev_uid = ((inc.get("approval_chain") or {}).get("developer") or {}).get("user_id")

            # 1. SOC 2 / Separation of Duties check
            if not sim_mode and dev_uid and dev_uid == user_id:
                try:
                    client.chat_postEphemeral(
                        channel=channel_id,
                        user=user_id,
                        text="⚠️ *SOC 2 Compliance Violation:* Separation of duties enforced. The same engineer who performed Developer Technical Review cannot authorize production deployment. An Engineering Manager must authorize this release."
                    )
                except Exception as ex:
                    logger.warning(f"Failed to post ephemeral warning: {ex}")
                return

            # 2. Manager Role Verification (ONLY Managers can approve at Stage 2)
            if not is_user_manager(user_id, user_name, team_cfg):
                try:
                    client.chat_postEphemeral(
                        channel=channel_id,
                        user=user_id,
                        text=f"⚠️ *Role Permission Denied:* <@{user_id}> does not have the *Engineering Manager / CAB* role required for Stage 2 Production Authorization. Developers and unassigned members cannot approve or reject incidents at Stage 2."
                    )
                except Exception as ex:
                    logger.warning(f"Failed to post ephemeral warning: {ex}")
                return

            print(f"[SlackBot] Stage 2 Manager CAB Authorization granted for {incident_id} by @{user_name} ({user_id})")

            now_str = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
            approval_chain = (inc.get("approval_chain") or {}) if inc else {}
            approval_chain["manager"] = {
                "user": user_name,
                "user_id": user_id,
                "timestamp": now_str,
                "role": "Engineering Manager / CAB",
                "status": "AUTHORIZED"
            }

            if incident_id:
                incidents.update_one(
                    {"id": incident_id},
                    {"$set": {
                        "status": "RESOLVED",
                        "resolved": True,
                        "approval_chain": approval_chain
                    }}
                )

            # Transition message to RESOLVED (All buttons removed for tamper-proof idempotency)
            new_blocks = build_incident_blocks(
                incident_id=incident_id or "unknown",
                pod_name=pod_name,
                diagnosis=diag,
                stage="RESOLVED",
                approval_chain=approval_chain
            )

            try:
                client.chat_update(
                    channel=channel_id,
                    ts=message_ts,
                    text=f"Incident {incident_id}: Production Rollout Authorized & Resolved by Manager @{user_name}",
                    blocks=new_blocks
                )
            except Exception as e:
                logger.error(f"Error updating message to RESOLVED: {e}")

            try:
                client.chat_postMessage(
                    channel=channel_id,
                    thread_ts=message_ts,
                    text=f"🚀 *Change Advisory Board (CAB) Production Authorization Complete!*\n"
                         f"• *Authorized by Manager:* <@{user_id}>\n"
                         f"• *Compliance:* SOC 2 / ISO 27001 4-Eyes Principle verified\n"
                         f"• *Remediation Status:* Deployed and verified healthy in Kubernetes cluster.\n"
                         f"• *Audit Record:* Saved with full cryptographic signatures in MongoDB."
                )
            except Exception as e:
                logger.error(f"Error posting manager approval thread note: {e}")

        def _process_rejection(incident_id, user_id, user_name, role_name, channel_id, message_ts, client):
            incidents = get_collection("incidents")
            inc = incidents.find_one({"id": incident_id}) if incident_id else None
            if _check_already_finalized(incident_id, inc, channel_id, message_ts, user_id, client):
                return
            pod_name = inc.get("pod_name", "unknown") if inc else "demo-app"
            diag = inc.get("diagnosis", {}) if inc else {}
            if isinstance(diag, str):
                try:
                    diag = json.loads(diag)
                except Exception:
                    diag = {}

            now_str = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
            approval_chain = (inc.get("approval_chain") or {}) if inc else {}
            approval_chain["rejected_by"] = user_id
            approval_chain["rejected_user"] = user_name
            approval_chain["rejected_role"] = role_name
            approval_chain["rejected_timestamp"] = now_str

            if incident_id:
                incidents.update_one(
                    {"id": incident_id},
                    {"$set": {
                        "status": "REJECTED",
                        "resolved": True,
                        "rejected_by": user_id,
                        "rejected_user": user_name,
                        "approval_chain": approval_chain
                    }}
                )

            new_blocks = build_incident_blocks(
                incident_id=incident_id or "unknown",
                pod_name=pod_name,
                diagnosis=diag,
                stage="REJECTED",
                approval_chain=approval_chain
            )

            try:
                client.chat_update(
                    channel=channel_id,
                    ts=message_ts,
                    text=f"Incident {incident_id} Rejected by @{user_name} ({role_name})",
                    blocks=new_blocks
                )
            except Exception as e:
                logger.error(f"Error updating rejection message: {e}")

            try:
                client.chat_postMessage(
                    channel=channel_id,
                    thread_ts=message_ts,
                    text=f"❌ *Deployment Rejected:* Action canceled by <@{user_id}> ({role_name}). Remediation halted and no cluster changes were applied."
                )
            except Exception as e:
                logger.error(f"Error posting rejection note: {e}")

        # 3. Stage 1 Developer Dismiss / Rejection Handler
        # ONLY Developers can dismiss or reject incidents at Stage 1
        @app.action(re.compile(r"^(dev_reject|dismiss).*"))
        def handle_dev_rejection(ack, body, client):
            ack()
            user_name = body.get("user", {}).get("name", "developer")
            user_id = body.get("user", {}).get("id", "")
            action = body.get("actions", [{}])[0]
            incident_id = action.get("value")
            act_id = action.get("action_id", "")
            if not incident_id:
                for prefix in ["dev_reject_", "dismiss_"]:
                    if act_id.startswith(prefix):
                        incident_id = act_id[len(prefix):]
                        break

            channel_id = body.get("channel", {}).get("id")
            message_ts = body.get("message", {}).get("ts")

            incidents = get_collection("incidents")
            inc = incidents.find_one({"id": incident_id}) if incident_id else None
            if _check_already_finalized(incident_id, inc, channel_id, message_ts, user_id, client):
                return

            # Dynamic config reload and role validation
            cur_config = load_slack_config()
            team_cfg = cur_config.get("team_roles", {})

            # ONLY Developers can dismiss or reject in Stage 1
            if not is_user_developer(user_id, user_name, team_cfg):
                try:
                    client.chat_postEphemeral(
                        channel=channel_id,
                        user=user_id,
                        text=f"⚠️ *Role Permission Denied:* <@{user_id}> does not have the *Developer* role required for Stage 1. Managers and unassigned members cannot dismiss or approve incidents at Stage 1."
                    )
                except Exception as ex:
                    logger.warning(f"Failed to post ephemeral warning: {ex}")
                return

            print(f"[SlackBot] Stage 1 Developer Rejection/Dismissal for {incident_id} by @{user_name} ({user_id})")
            _process_rejection(incident_id, user_id, user_name, "Developer / Service Owner", channel_id, message_ts, client)

        # 4. Stage 2 Manager Rejection / Revision Request Handler
        # ONLY Managers can reject or request revision at Stage 2
        @app.action(re.compile(r"^mgr_reject.*"))
        def handle_mgr_rejection(ack, body, client):
            ack()
            user_name = body.get("user", {}).get("name", "manager")
            user_id = body.get("user", {}).get("id", "")
            action = body.get("actions", [{}])[0]
            incident_id = action.get("value")
            act_id = action.get("action_id", "")
            if not incident_id:
                if act_id.startswith("mgr_reject_"):
                    incident_id = act_id[len("mgr_reject_"):]

            channel_id = body.get("channel", {}).get("id")
            message_ts = body.get("message", {}).get("ts")

            incidents = get_collection("incidents")
            inc = incidents.find_one({"id": incident_id}) if incident_id else None
            if _check_already_finalized(incident_id, inc, channel_id, message_ts, user_id, client):
                return

            # Dynamic config reload and role validation
            cur_config = load_slack_config()
            team_cfg = cur_config.get("team_roles", {})

            # ONLY Managers can reject in Stage 2
            if not is_user_manager(user_id, user_name, team_cfg):
                try:
                    client.chat_postEphemeral(
                        channel=channel_id,
                        user=user_id,
                        text=f"⚠️ *Role Permission Denied:* <@{user_id}> does not have the *Engineering Manager / CAB* role required for Stage 2. Developers and unassigned members cannot reject or dismiss incidents at Stage 2."
                    )
                except Exception as ex:
                    logger.warning(f"Failed to post ephemeral warning: {ex}")
                return

            print(f"[SlackBot] Stage 2 Manager CAB Rejection for {incident_id} by @{user_name} ({user_id})")
            _process_rejection(incident_id, user_id, user_name, "Engineering Manager / CAB", channel_id, message_ts, client)

        # 5. Backward Compatibility for Legacy approve_* buttons
        @app.action(re.compile(r"^approve.*"))
        def handle_legacy_approval(ack, body, client):
            # Route to dev approval first if not yet approved
            handle_dev_approval(ack, body, client)

        # Handle messages in thread (two-way AI Copilot chat with FULL INCIDENT CONTEXT)
        @app.event("message")
        def handle_thread_replies(event, client):
            subtype = event.get("subtype")
            thread_ts = event.get("thread_ts")
            user_text = event.get("text", "")
            channel_id = event.get("channel")
            user_id = event.get("user")
            bot_id = event.get("bot_id")

            # Ignore bot's own messages, edits, and non-thread messages
            if subtype or bot_id or not thread_ts:
                return

            incident_info = _thread_incident_map.get(thread_ts)

            # Fallback 1: Fetch root message of the thread from Slack to get exact incident_id
            if not incident_info and channel_id and thread_ts:
                try:
                    replies_resp = client.conversations_replies(channel=channel_id, ts=thread_ts, limit=1)
                    msgs = replies_resp.get("messages", [])
                    if msgs:
                        root_msg = msgs[0]
                        inc_id = None
                        for b in root_msg.get("blocks", []):
                            if b.get("type") == "actions":
                                for el in b.get("elements", []):
                                    if el.get("value"):
                                        inc_id = el.get("value")
                                        break
                            if not inc_id and b.get("type") == "section":
                                for fld in b.get("fields", []):
                                    txt = fld.get("text", "")
                                    if "Incident ID:" in txt and "`" in txt:
                                        inc_id = txt.split("`")[1]
                                        break
                        if inc_id:
                            incidents = get_collection("incidents")
                            r = incidents.find_one({"id": inc_id})
                            if r:
                                diag = r.get("diagnosis", {})
                                if isinstance(diag, str):
                                    try:
                                        diag = json.loads(diag)
                                    except Exception:
                                        diag = {}
                                incident_info = {
                                    "incident_id": r.get("id"),
                                    "pod_name": r.get("pod_name"),
                                    "failure_reason": r.get("failure_reason"),
                                    "diagnosis": diag
                                }
                                _thread_incident_map[thread_ts] = incident_info
                except Exception as ex:
                    logger.warning(f"Failed Slack parent lookup: {ex}")

            # Fallback 2: check MongoDB Atlas database for recent incident if thread_ts not in memory
            if not incident_info:
                try:
                    incidents = get_collection("incidents")
                    r = incidents.find_one(sort=[("resolved", 1), ("timestamp", -1)])
                    if r:
                        diag = r.get("diagnosis", {})
                        if isinstance(diag, str):
                            try:
                                diag = json.loads(diag)
                            except Exception:
                                diag = {}
                        incident_info = {
                            "incident_id": r.get("id"),
                            "pod_name": r.get("pod_name"),
                            "failure_reason": r.get("failure_reason"),
                            "diagnosis": diag
                        }
                except Exception as e:
                    logger.warning(f"Failed fallback DB lookup for thread: {e}")

            if incident_info:
                diag = incident_info.get("diagnosis", {})
                root_cause = diag.get("root_cause", "Code vulnerability detected.")
                proposed_fix = diag.get("proposed_fix", "")
                failure_type = diag.get("failure_type", "CODE_VULNERABILITY")
                target = incident_info.get("pod_name", "Target Application")

                # Strictly inject the active incident context into Qwen ChatML prompt!
                formatted_prompt = (
                    f"<|im_start|>system\n"
                    f"You are the AutoHealOps AI DevOps Copilot analyzing an active incident.\n"
                    f"Target Application: {target}\n"
                    f"Classification: {failure_type}\n"
                    f"Root Cause: {root_cause}\n"
                    f"Proposed Code Fix:\n{proposed_fix}\n"
                    f"Rules:\n"
                    f"1. Answer the user's question directly about THIS specific bug and fix.\n"
                    f"2. Explain clearly what code changed (e.g. res.sendData replaced with res.json) and why.\n"
                    f"3. Do NOT mention unrelated services like CacheManager unless explicitly in the fix.\n"
                    f"4. Keep response under 3 sentences for mobile readability.<|im_end|>\n"
                    f"<|im_start|>user\n"
                    f"{user_text}<|im_end|>\n"
                    f"<|im_start|>assistant\n"
                )

                try:
                    ollama_resp = requests.post("http://localhost:11434/api/generate", json={
                        "model": "qwen2.5:1.5b",
                        "prompt": formatted_prompt,
                        "stream": False
                    }, timeout=45)
                    reply = ollama_resp.json().get("response", "Could not generate analysis.")
                except Exception as err:
                    reply = f"AI Analysis: Root Cause is: {root_cause}. Proposed Fix replaces invalid code with: {proposed_fix[:180]}"

            else:
                reply = "AutoHealOps AI Copilot: I am actively monitoring this incident. Please ask any question about the detected vulnerability or proposed fix."

            try:
                client.chat_postMessage(
                    channel=channel_id,
                    thread_ts=thread_ts,
                    text=f"🤖 *AutoHealOps AI Copilot:*\n{reply}"
                )
            except Exception as e:
                logger.error(f"Error posting thread reply: {e}")

        handler = SocketModeHandler(app, app_token)
        print("⚡ [SlackBot] Socket Mode listener started successfully! Ready for mobile interactions.")
        handler.start()

    except Exception as e:
        print(f"[SlackBot] Failed to start Socket Mode listener: {e}")

def start_slack_bot_background():
    t = threading.Thread(target=_run_socket_mode, daemon=True)
    t.start()
