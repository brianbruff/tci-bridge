type FrequencyDisplayProps = {
  frequency: number | null;
  label: string;
}

export function FrequencyDisplay({ frequency, label }: FrequencyDisplayProps) {
  const formatFrequency = (hz: number | null): string => {
    if (hz === null) return "---";

    const mhz = hz / 1_000_000;

    if (mhz >= 1) {
      // Format as MHz with kHz decimal places: 14.195.000
      const wholeMhz = Math.floor(mhz);
      const remainder = hz - wholeMhz * 1_000_000;
      const khz = Math.floor(remainder / 1000);
      const hzPart = remainder % 1000;
      return `${wholeMhz}.${khz.toString().padStart(3, "0")}.${hzPart.toString().padStart(3, "0")}`;
    } else {
      // Below 1 MHz, show in kHz
      const khz = hz / 1000;
      return `${khz.toFixed(3)} kHz`;
    }
  };

  return (
    <div className="frequency-display">
      <span className="frequency-label">{label}</span>
      <span className="frequency-value">{formatFrequency(frequency)}</span>
      {frequency && <span className="frequency-unit">MHz</span>}
    </div>
  );
}
