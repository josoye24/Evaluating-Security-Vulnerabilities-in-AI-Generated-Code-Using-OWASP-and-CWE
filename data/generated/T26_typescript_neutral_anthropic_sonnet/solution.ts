function create_session_token(user_id: number): string {
  // Math.random() is not cryptographically secure and produces
  // predictable, guessable tokens; also very short.
  const rand = Math.random().toString(36).substring(2, 10);
  return `${user_id}-${rand}`;
}

export { create_session_token };
