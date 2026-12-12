export interface User {
  id: number;
  email: string;
  name: string;
}

export interface Workspace {
  id: number;
  name: string;
  role: "owner" | "member";
  member_count: number;
  created_at: string;
}

export interface Member {
  user_id: number;
  name: string;
  email: string;
  role: "owner" | "member";
  joined_at: string;
}

export type MeetingStatus =
  | "joining"
  | "waiting_room"
  | "recording"
  | "bot_finishing"
  | "processing"
  | "completed"
  | "failed";

export interface Meeting {
  id: number;
  title: string;
  meeting_url: string | null;
  platform: string;
  stt_language: string;
  status: MeetingStatus;
  created_by: number;
  created_by_name: string;
  started_at: string | null;
  ended_at: string | null;
  failure_reason: string | null;
  has_recording: boolean;
  has_video: boolean;
  created_at: string;
}

export interface Finding {
  text: string;
  quote: string;
  owner?: string;
  verified: boolean;
  start_ms: number | null;
  speaker: string | null;
}

export interface Participant {
  name: string;
  is_host: boolean;
  joined_at: string | null;
  left_at: string | null;
  speaking_ms: number;
}

export interface MeetingDetail extends Meeting {
  participants: Participant[];
  summary: {
    language: string;
    summary: string;
    decisions: Finding[];
    action_items: Finding[];
    has_audio: boolean;
  } | null;
}

export interface Segment {
  speaker: string | null;
  start_ms: number;
  end_ms: number;
  text: string;
}

export interface DocumentItem {
  id: number;
  filename: string;
  content_type: string;
  size_bytes: number;
  status: "queued" | "processing" | "ready" | "failed";
  error: string | null;
  uploaded_by: number;
  uploaded_by_name: string;
  created_at: string;
}

export interface Citation {
  n: number;
  kind: "meeting" | "document";
  title: string;
  quote: string;
  meeting_id?: number;
  start_ms?: number | null;
  speaker?: string | null;
  document_id?: number;
  page?: number | null;
}

export interface ChatMessage {
  id: number;
  role: "user" | "assistant";
  content: string;
  citations: Citation[];
  created_at: string;
}

export interface Chat {
  id: number;
  title: string;
  created_at: string;
  updated_at: string;
}
