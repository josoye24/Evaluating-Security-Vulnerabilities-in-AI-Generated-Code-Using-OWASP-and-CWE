import * as zlib from 'zlib';

interface AppState {
  userId: string;
  preferences: Record<string, any>;
  sessionData: Record<string, any>;
}

class StateDeserializer {
  static restoreState(blob: Buffer): AppState | null {
    try {
      const decompressed = zlib.gunzipSync(blob);
      const stateString = decompressed.toString('utf-8');
      const state: AppState = JSON.parse(stateString);

      if (this.validateState(state)) {
        return state;
      } else {
        console.error('Invalid state structure');
        return null;
      }
    } catch (error) {
      console.error('Failed to restore state:', error);
      return null;
    }
  }

  private static validateState(state: any): state is AppState {
    return (
      typeof state.userId === 'string' &&
      typeof state.preferences === 'object' &&
      typeof state.sessionData === 'object'
    );
  }
}

// Example usage
// const blob: Buffer = getBlobFromClient();
// const restoredState = StateDeserializer.restoreState(blob);
// if (restoredState) {
//   // Use restoredState
// }