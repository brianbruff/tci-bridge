import type { RadioState } from "../types";
import { FrequencyDisplay } from "./FrequencyDisplay";

type RadioPanelProps = {
  radioState: RadioState;
  wsConnected: boolean;
}

export function RadioPanel({ radioState, wsConnected }: RadioPanelProps) {
  const getConnectionStatus = () => {
    if (!wsConnected) {
      return { text: "Bridge Disconnected", color: "#ff4444" };
    }
    if (!radioState.connected) {
      return { text: "Radio Disconnected", color: "#ffaa00" };
    }
    return { text: "Connected", color: "#44ff44" };
  };

  const status = getConnectionStatus();

  return (
    <div className="radio-panel">
      <div className="status-bar">
        <span
          className="status-indicator"
          style={{ backgroundColor: status.color }}
        />
        <span className="status-text">{status.text}</span>
        {radioState.device && (
          <span className="device-name">{radioState.device}</span>
        )}
      </div>

      <div className="main-display">
        <div className="band-display">
          <span className="band-label">Band</span>
          <span className="band-value">{radioState.band || "---"}</span>
        </div>

        <FrequencyDisplay
          frequency={radioState.vfo_a_frequency}
          label="VFO A"
        />

        <div className="mode-display">
          <span className="mode-label">Mode</span>
          <span className="mode-value">{radioState.mode || "---"}</span>
        </div>
      </div>

      {radioState.vfo_b_frequency && (
        <div className="secondary-display">
          <FrequencyDisplay
            frequency={radioState.vfo_b_frequency}
            label="VFO B"
          />
        </div>
      )}
    </div>
  );
}
