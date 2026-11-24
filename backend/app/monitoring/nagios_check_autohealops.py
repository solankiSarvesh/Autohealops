#!/usr/bin/env python3
"""
Nagios Check Plugin for AutoHealOps Kubernetes Monitoring
---------------------------------------------------------
Complies with the official Nagios Plugin Development Guidelines:
Exit 0: OK       - All pods healthy, no restart threshold breached.
Exit 1: WARNING  - High restart count or warning state detected.
Exit 2: CRITICAL - Container CrashLoopBackOff, ErrImageNeverPull, or failure detected.
Exit 3: UNKNOWN  - Kubernetes API unreachable or invalid arguments.

Performance Data (perfdata):
  'healthy_pods'=count 'failed_pods'=count 'restarts'=count;warn;crit;0;
"""

import sys
import os
import argparse

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

# Nagios Standard Exit Codes
NAGIOS_OK = 0
NAGIOS_WARNING = 1
NAGIOS_CRITICAL = 2
NAGIOS_UNKNOWN = 3

CRITICAL_WAITING_REASONS = [
    "CrashLoopBackOff",
    "ErrImagePull",
    "ImagePullBackOff",
    "ErrImageNeverPull",
    "OOMKilled"
]

def check_autohealops(namespace: str = "default", warn_restarts: int = 5, crit_restarts: int = 10, trigger_heal: bool = True):
    try:
        from kubernetes import client, config
        config.load_kube_config()
        v1 = client.CoreV1Api()
    except Exception as e:
        print(f"AUTOHEALOPS UNKNOWN - Cannot connect to Kubernetes API: {e}")
        sys.exit(NAGIOS_UNKNOWN)

    try:
        pods = v1.list_namespaced_pod(namespace)
    except Exception as e:
        print(f"AUTOHEALOPS UNKNOWN - Error listing pods in namespace '{namespace}': {e}")
        sys.exit(NAGIOS_UNKNOWN)

    total_pods = len(pods.items)
    healthy_pods = 0
    failed_pods = []
    max_restarts = 0
    warning_pods = []

    for pod in pods.items:
        pod_name = pod.metadata.name
        is_healthy = True
        pod_restarts = 0

        if pod.status.container_statuses:
            for cs in pod.status.container_statuses:
                pod_restarts += cs.restart_count
                if cs.state.waiting and cs.state.waiting.reason in CRITICAL_WAITING_REASONS:
                    is_healthy = False
                    failed_pods.append(f"{pod_name} ({cs.state.waiting.reason})")
                elif cs.state.terminated and cs.state.terminated.exit_code != 0:
                    is_healthy = False
                    failed_pods.append(f"{pod_name} (Exit code {cs.state.terminated.exit_code})")

        if pod_restarts > max_restarts:
            max_restarts = pod_restarts

        if is_healthy and pod.status.phase == "Running":
            healthy_pods += 1
            if pod_restarts >= crit_restarts:
                failed_pods.append(f"{pod_name} ({pod_restarts} restarts)")
            elif pod_restarts >= warn_restarts:
                warning_pods.append(f"{pod_name} ({pod_restarts} restarts)")
        elif not is_healthy:
            pass
        else:
            if pod.status.phase != "Running":
                failed_pods.append(f"{pod_name} (Phase: {pod.status.phase})")

    # Build Nagios Performance Data
    perfdata = f"'total_pods'={total_pods} 'healthy_pods'={healthy_pods} 'failed_pods'={len(failed_pods)} 'restarts'={max_restarts};{warn_restarts};{crit_restarts};0;"

    if failed_pods:
        failed_desc = ", ".join(failed_pods[:3])
        print(f"AUTOHEALOPS CRITICAL - Critical pod failures in '{namespace}': {failed_desc} | {perfdata}")
        if trigger_heal:
            try:
                from app.monitoring.watchdog_monitor import KubernetesWatchdog
                dog = KubernetesWatchdog(namespace=namespace)
                dog.run_once()
            except Exception:
                pass
        sys.exit(NAGIOS_CRITICAL)

    if warning_pods:
        warn_desc = ", ".join(warning_pods[:3])
        print(f"AUTOHEALOPS WARNING - High pod restart counts in '{namespace}': {warn_desc} | {perfdata}")
        sys.exit(NAGIOS_WARNING)

    print(f"AUTOHEALOPS OK - All {healthy_pods}/{total_pods} pods healthy in namespace '{namespace}' | {perfdata}")
    sys.exit(NAGIOS_OK)

def main():
    parser = argparse.ArgumentParser(description="Nagios check plugin for AutoHealOps Kubernetes cluster monitoring")
    parser.add_argument("-n", "--namespace", default="default", help="Kubernetes namespace (default: default)")
    parser.add_argument("-w", "--warning", type=int, default=5, help="Warning threshold for restarts (default: 5)")
    parser.add_argument("-c", "--critical", type=int, default=10, help="Critical threshold for restarts (default: 10)")
    parser.add_argument("--no-heal", action="store_true", help="Do not trigger AutoHealOps Slack alert automatically")
    args = parser.parse_args()

    check_autohealops(
        namespace=args.namespace,
        warn_restarts=args.warning,
        crit_restarts=args.critical,
        trigger_heal=not args.no_heal
    )

if __name__ == "__main__":
    main()
