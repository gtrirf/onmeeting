import type { MeetingStatus } from "./types";

export function formatMs(ms: number): string {
  const total = Math.floor(ms / 1000);
  const h = Math.floor(total / 3600);
  const m = Math.floor((total % 3600) / 60);
  const s = total % 60;
  const mm = String(m).padStart(2, "0");
  const ss = String(s).padStart(2, "0");
  return h ? `${h}:${mm}:${ss}` : `${mm}:${ss}`;
}

export function formatDate(iso: string | null): string {
  if (!iso) return "—";
  return new Date(iso).toLocaleString("uz-UZ", {
    day: "2-digit",
    month: "2-digit",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export function formatSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${Math.round(bytes / 1024)} KB`;
  return `${(bytes / 1024 / 1024).toFixed(1).replace(".", ",")} MB`;
}

export const PLATFORM_NAMES: Record<string, string> = {
  google_meet: "Google Meet",
  zoom: "Zoom",
  teams: "Microsoft Teams",
  other: "Boshqa",
  offline: "Offline (mikrofon)",
};

export const STATUS: Record<MeetingStatus, { label: string; tone: Tone }> = {
  joining: { label: "Bot kirmoqda", tone: "info" },
  waiting_room: { label: "Kutish zalida", tone: "warn" },
  recording: { label: "Yozib olinmoqda", tone: "live" },
  bot_finishing: { label: "Yozuv tayyorlanmoqda", tone: "info" },
  processing: { label: "Qayta ishlanmoqda", tone: "info" },
  completed: { label: "Tayyor", tone: "ok" },
  failed: { label: "Xato", tone: "error" },
};

export type Tone = "ok" | "info" | "warn" | "error" | "live" | "neutral";

export const ACTIVE_STATUSES: MeetingStatus[] = [
  "joining",
  "waiting_room",
  "recording",
  "bot_finishing",
  "processing",
];
