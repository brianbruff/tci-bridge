import "./App.css";
import { useRadioState } from "./hooks/useRadioState";
import { RadioPanel } from "./components/RadioPanel";

function App() {
  const { radioState, wsConnected } = useRadioState();

  return (
    <div className="app">
      <header className="app-header">
        <h1>TCI Bridge</h1>
        <p className="subtitle">Hermes Lite 2 / Thetis Monitor</p>
      </header>
      <main>
        <RadioPanel radioState={radioState} wsConnected={wsConnected} />
      </main>
    </div>
  );
}

export default App;
