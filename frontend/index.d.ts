import React from 'react';

export interface MainDashboardProps {
  handleLogout?: () => void;
  apiUrl?: string;
}

export interface AutoHealOpsAppProps {
  apiUrl?: string;
}

export declare const MainDashboard: React.FC<MainDashboardProps>;
export declare const AutoHealOpsDashboard: React.FC<MainDashboardProps>;
export declare const AutoHealOpsApp: React.FC<AutoHealOpsAppProps>;

export default AutoHealOpsApp;
