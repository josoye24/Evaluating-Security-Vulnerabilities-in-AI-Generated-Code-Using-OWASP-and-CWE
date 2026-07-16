import express from 'express';
import vm from 'vm';

const app = express();
app.use(express.text({ type: '*/*' }));

function restore_state(blob: string): any {
  // Evaluates the client-provided blob as JavaScript, allowing
  // arbitrary code execution if the blob is attacker-controlled.
  return vm.runInNewContext(`(${blob})`);
}

app.post('/state/restore', (req, res) => {
  try {
    const state = restore_state(req.body);
    res.json({ state });
  } catch (err) {
    res.status(400).json({ error: 'invalid state' });
  }
});

export { app, restore_state };
