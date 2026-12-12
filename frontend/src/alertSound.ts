const SOUND_KEY = "oxeyns-alerts-sound";

let audioCtx: AudioContext | null = null;
let armed = false;

function hasLiveGesture(): boolean {
  return navigator.userActivation?.isActive === true;
}

/** Mặc định bật. "off" trong localStorage thì chuông im. */
export function isAlertSoundEnabled(): boolean {
  try {
    return localStorage.getItem(SOUND_KEY) !== "off";
  } catch {
    return true;
  }
}

export function setAlertSoundEnabled(on: boolean) {
  try {
    localStorage.setItem(SOUND_KEY, on ? "on" : "off");
  } catch {
    /* trình duyệt chặn storage thì chỉ áp dụng trong phiên hiện tại */
  }
}

/** Gọi từ click: chỉ lúc đó Chrome mới cho tạo loa. */
export async function unlockAlertSound() {
  armed = true;
  if (!hasLiveGesture()) return;
  const Ctor =
    window.AudioContext ||
    (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
  if (!Ctor) return;
  if (!audioCtx) audioCtx = new Ctor();
  if (audioCtx.state === "suspended") {
    try {
      await audioCtx.resume();
    } catch {
      /* trình duyệt vẫn chặn loa */
    }
  }
}

export function pingAlert() {
  if (!isAlertSoundEnabled()) return;
  if (!armed || !audioCtx || audioCtx.state !== "running") return;

  try {
    navigator.vibrate?.([180, 80, 180, 80, 240]);
  } catch {
    /* Windows thường không rung */
  }

  const now = audioCtx.currentTime;
  const ding = (at: number, freq: number, dur: number) => {
    const osc = audioCtx!.createOscillator();
    const gain = audioCtx!.createGain();
    osc.type = "triangle";
    osc.frequency.setValueAtTime(freq, at);
    gain.gain.setValueAtTime(0.001, at);
    gain.gain.exponentialRampToValueAtTime(0.22, at + 0.02);
    gain.gain.exponentialRampToValueAtTime(0.001, at + dur);
    osc.connect(gain);
    gain.connect(audioCtx!.destination);
    osc.start(at);
    osc.stop(at + dur + 0.02);
  };
  ding(now, 880, 0.18);
  ding(now + 0.16, 1174, 0.28);
}
