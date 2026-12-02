import assert from "node:assert/strict";
import test from "node:test";
import { SandboxPrediction } from "./sandboxPrediction.ts";

function activeSession() {
  const session = new SandboxPrediction();
  session.setFocused(true);
  session.setEnabled(true);
  return session;
}

test("starts off and requires a Bangla word followed by a space", () => {
  const session = new SandboxPrediction();
  session.setFocused(true);
  assert.equal(session.begin(false), null);
  session.setEnabled(true);
  assert.equal(session.commit(session.begin(false), "আমি", false), null);
  assert.deepEqual(session.commit(session.begin(false), " ", true), ["<s>", "আমি"]);
  assert.equal(session.commit(session.begin(false), " ", true), null);
  assert.deepEqual(session.commit(session.begin(false), "আজ ", true), ["আমি", "আজ"]);
});

test("keeps ordered commits but drops a response once typing resumes", () => {
  const session = activeSession();
  const first = session.begin(false);
  const second = session.begin(false);
  assert.equal(session.commit(first, "আমি ", true), null);
  assert.equal(session.isCurrent(first), false);
  assert.deepEqual(session.commit(second, "আজ ", true), ["আমি", "আজ"]);
  assert.equal(session.accept(first, "বাড়ি"), null);
  const selected = session.accept(second, "বাড়ি");
  assert.deepEqual(selected.history, ["আজ", "বাড়ি"]);
  assert.equal(session.isCurrent(selected.ticket), true);
  assert.equal(session.accept(second, "যাই"), null);
});

test("clears history on edit, focus loss, disable, punctuation and mixed text", () => {
  const session = activeSession();
  const first = session.begin(false);
  session.invalidate(true);
  assert.equal(session.commit(first, "আমি ", true), null);
  assert.deepEqual(session.commit(session.begin(false), "আজ ", true), ["<s>", "আজ"]);

  for (const text of ["। ", "Bangla ", "আজ২ "]) {
    assert.equal(session.commit(session.begin(false), text, true), null);
    assert.deepEqual(session.commit(session.begin(false), "আমি ", true), ["<s>", "আমি"]);
  }
  const beforeBlur = session.begin(false);
  session.setFocused(false);
  assert.equal(session.isCurrent(beforeBlur), false);
  assert.equal(session.begin(false), null);
  session.setFocused(true);
  assert.deepEqual(session.commit(session.begin(false), "আজ ", true), ["<s>", "আজ"]);
  const beforeDisable = session.begin(false);
  session.setEnabled(false);
  assert.equal(session.commit(beforeDisable, "আমি ", true), null);
  assert.equal(session.accept(beforeDisable, "আমি"), null);
});
