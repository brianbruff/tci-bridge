export type RadioState = {
  connected: boolean;
  device: string | null;
  protocol_version: string | null;
  vfo_a_frequency: number | null;
  vfo_b_frequency: number | null;
  mode: string | null;
  dds_frequency: number | null;
  band: string | null;
}

export type WebSocketMessage = {
  type: "state_update" | "connection_status" | "error";
  data: RadioState;
}
