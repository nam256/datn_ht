/** JWT theo từng tab. Hai tab cùng trang có thể đăng nhập hai tài khoản. */

const TOKEN_KEY = "token";

function blank(value: string | null): value is null {
  return !value || value === "null" || value === "undefined";
}

export function readStoredToken(): string | null {
  const current = sessionStorage.getItem(TOKEN_KEY);
  if (!blank(current)) return current;
  const shared = localStorage.getItem(TOKEN_KEY);
  if (blank(shared)) return null;
  sessionStorage.setItem(TOKEN_KEY, shared);
  localStorage.removeItem(TOKEN_KEY);
  return shared;
}

export function isStoredTokenValid(): boolean {
  const token = readStoredToken();
  if (!token) return false;
  try {
    const part = token.split(".")[1];
    if (!part) return false;
    const payload = JSON.parse(atob(part.replace(/-/g, "+").replace(/_/g, "/"))) as { exp?: number };
    if (!payload.exp) return false;
    return payload.exp * 1000 > Date.now();
  } catch {
    return false;
  }
}

export function clearStoredToken(): void {
  sessionStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(TOKEN_KEY);
}

export function saveStoredToken(token: string): void {
  sessionStorage.setItem(TOKEN_KEY, token);
  localStorage.removeItem(TOKEN_KEY);
}
