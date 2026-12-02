// A word starts with a Bengali letter and may contain Bengali marks and joiners.
const BENGALI_WORD = /^(?=\p{Letter})(?:(?=\p{Script=Bengali})[\p{Letter}\p{Mark}]|[\u200C\u200D])+$/u;
const SPACE = /^[ \t]+$/;

export function isBanglaWord(text: string) {
  return BENGALI_WORD.test(text.normalize("NFC"));
}

export type PredictionTicket = { revision: number; epoch: number };

export class SandboxPrediction {
  private revision = 0;
  private epoch = 0;
  private history: string[] = [];
  private unfinishedWord = "";
  private enabled = false;
  private focused = false;

  setEnabled(enabled: boolean) {
    this.enabled = enabled;
    this.invalidate(true);
  }

  isEnabled() {
    return this.enabled;
  }

  setFocused(focused: boolean) {
    this.focused = focused;
    if (!focused) this.invalidate(true);
  }

  invalidate(resetContext = false) {
    this.revision++;
    if (resetContext) {
      this.epoch++;
      this.history = [];
      this.unfinishedWord = "";
    }
  }

  begin(resetContext: boolean): PredictionTicket | null {
    this.invalidate(resetContext);
    return this.enabled && this.focused
      ? { revision: this.revision, epoch: this.epoch }
      : null;
  }

  isCurrent(ticket: PredictionTicket) {
    return this.enabled && this.focused && this.revision === ticket.revision;
  }

  commit(ticket: PredictionTicket, text: string | null, boundary: boolean) {
    if (ticket.epoch !== this.epoch || !text) return null;
    const word = text.trim().normalize("NFC");
    if (isBanglaWord(word)) {
      this.unfinishedWord = (this.unfinishedWord + word).normalize("NFC");
    } else if (!SPACE.test(text)) {
      this.history = [];
      this.unfinishedWord = "";
      return null;
    }
    if (!boundary || !this.unfinishedWord) return null;
    this.history = [...this.history.slice(-1), this.unfinishedWord];
    this.unfinishedWord = "";
    if (!this.isCurrent(ticket)) return null;
    return this.history.length === 1 ? ["<s>", this.history[0]] : [...this.history];
  }

  accept(ticket: PredictionTicket, word: string) {
    if (!this.isCurrent(ticket)) return null;
    const current = this.begin(false);
    if (!current) return null;
    const history = this.commit(current, word, true);
    return history && { ticket: current, history };
  }
}
