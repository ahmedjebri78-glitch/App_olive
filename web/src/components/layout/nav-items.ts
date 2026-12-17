import {
  AudioLines,
  Bell,
  Bot,
  CloudSun,
  Cpu,
  History,
  Wheat,
  LayoutDashboard,
  ScanLine,
  Settings,
  ShieldAlert,
  User,
  type LucideIcon,
} from "lucide-react";

export interface NavItem {
  href: string;
  key: string; // message key under "nav"
  icon: LucideIcon;
}

export const mainNav: NavItem[] = [
  { href: "/dashboard", key: "dashboard", icon: LayoutDashboard },
  { href: "/scan", key: "scan", icon: ScanLine },
  { href: "/assistant", key: "assistant", icon: Bot },
  { href: "/voice", key: "voice", icon: AudioLines },
  { href: "/weather", key: "weather", icon: CloudSun },
  { href: "/nodes", key: "nodes", icon: Cpu },
  { href: "/harvest", key: "harvest", icon: Wheat },
  { href: "/risk", key: "risk", icon: ShieldAlert },
  { href: "/history", key: "history", icon: History },
  { href: "/notifications", key: "notifications", icon: Bell },
];

export const accountNav: NavItem[] = [
  { href: "/profile", key: "profile", icon: User },
  { href: "/settings", key: "settings", icon: Settings },
];

/** The 4 destinations pinned in the mobile bottom bar; the rest live under "More". */
export const bottomNav = ["/dashboard", "/scan", "/voice", "/assistant"];

export function isActive(pathname: string, href: string) {
  return pathname === href || pathname.startsWith(`${href}/`);
}
