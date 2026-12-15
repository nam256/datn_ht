import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useLocation } from "react-router-dom";
import { getDemoAccounts, recoverSoleAdminPassword, requestPasswordReset } from "../api";
import PasswordField from "../components/PasswordField";
import ThemeToggle from "../components/ThemeToggle";
import { VAI_TRO, nhan } from "../labels";

type Props = { onLogin: (u: string, p: string) => Promise<void>; sessionExpired?: boolean };

type DemoAccount = { user: string; pass: string; role: string };

const TAI_KHOAN_MAC_DINH: DemoAccount[] = [
  { user: "thu_kho", pass: "kho123", role: "thu_kho" },
  { user: "ky_thuat", pass: "kt123", role: "ky_thuat" },
  { user: "ql_nm", pass: "ql123", role: "ql_nm" },
  { user: "lab", pass: "lab123", role: "lab" },
  { user: "attp", pass: "attp123", role: "attp" },
  { user: "admin", pass: "admin123", role: "admin" },
];

export default function Login({ onLogin, sessionExpired }: Props) {
  const location = useLocation();
  const [username, setUsername] = useState("thu_kho");
  const [password, setPassword] = useState("kho123");
  const [accounts, setAccounts] = useState<DemoAccount[]>(TAI_KHOAN_MAC_DINH);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [forgotOpen, setForgotOpen] = useState(false);
  const [forgotUser, setForgotUser] = useState("");
  const [forgotReason, setForgotReason] = useState("");
  const [forgotMsg, setForgotMsg] = useState("");
  const [forgotErr, setForgotErr] = useState("");
  const [forgotBusy, setForgotBusy] = useState(false);
  const [recoverContact, setRecoverContact] = useState("");
  const [recoverPassword, setRecoverPassword] = useState("");
  const [recoverConfirm, setRecoverConfirm] = useState("");
  const [recoverMsg, setRecoverMsg] = useState("");
  const [recoverErr, setRecoverErr] = useState("");
  const [recoverBusy, setRecoverBusy] = useState(false);
  const accountsRef = useRef(accounts);
  const usernameRef = useRef(username);
  accountsRef.current = accounts;
  usernameRef.current = username;

  const refreshAccounts = useCallback(async () => {
    try {
      const rows = await getDemoAccounts();
      if (rows.length === 0) return;
      const next = rows.map((row) => ({ user: row.username, pass: row.password, role: row.role }));
      const name = usernameRef.current;
      const previous = accountsRef.current.find((row) => row.user === name);
      setAccounts(next);
      setPassword((current) => {
        const selected = next.find((row) => row.user === name);
        if (!selected) return current;
        const fallback = TAI_KHOAN_MAC_DINH.find((row) => row.user === name);
        if (current === previous?.pass || (fallback && current === fallback.pass)) return selected.pass;
        return current;
      });
    } catch {
      // Giữ thẻ đang hiện nếu máy chủ chưa trả lời.
    }
  }, []);

  useEffect(() => {
    void refreshAccounts();
    const timer = window.setInterval(() => void refreshAccounts(), 4000);
    window.addEventListener("focus", refreshAccounts);
    return () => {
      window.clearInterval(timer);
      window.removeEventListener("focus", refreshAccounts);
    };
  }, [refreshAccounts]);

  const scanBatchHint = useMemo(() => {
    const from = (location.state as { from?: { search?: string } } | null)?.from?.search || "";
    const saved = sessionStorage.getItem("oxeyns.returnTo") || "";
    const query = from || (saved.includes("?") ? saved.slice(saved.indexOf("?")) : "");
    return new URLSearchParams(query).get("batch");
  }, [location.state]);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await onLogin(username, password);
    } catch {
      setError("Sai tên đăng nhập hoặc mật khẩu");
    } finally {
      setLoading(false);
    }
  }

  function chonTaiKhoan(user: string, pass: string) {
    setUsername(user);
    setPassword(pass);
    setError("");
  }

  function moQuenMatKhau() {
    setForgotOpen((open) => !open);
    setForgotUser((current) => current || username);
    setForgotMsg("");
    setForgotErr("");
  }

  async function guiYeuCau(event: React.FormEvent) {
    event.preventDefault();
    setForgotMsg("");
    setForgotErr("");
    setForgotBusy(true);
    try {
      const result = await requestPasswordReset(forgotUser.trim(), forgotReason.trim());
      setForgotMsg(result.detail);
      setForgotReason("");
    } catch (err) {
      setForgotErr(err instanceof Error ? err.message : "Không gửi được yêu cầu.");
    } finally {
      setForgotBusy(false);
    }
  }

  async function datLaiMotMinh(event: React.FormEvent) {
    event.preventDefault();
    setRecoverMsg("");
    setRecoverErr("");
    if (recoverPassword.length < 6) {
      setRecoverErr("Mật khẩu mới cần ít nhất 6 ký tự.");
      return;
    }
    if (recoverPassword !== recoverConfirm) {
      setRecoverErr("Xác nhận mật khẩu không khớp.");
      return;
    }
    setRecoverBusy(true);
    try {
      const result = await recoverSoleAdminPassword(forgotUser.trim(), recoverContact.trim(), recoverPassword);
      setRecoverMsg(result.detail);
      setPassword(recoverPassword);
      setUsername(forgotUser.trim());
      setRecoverPassword("");
      setRecoverConfirm("");
      await refreshAccounts();
    } catch (err) {
      setRecoverErr(err instanceof Error ? err.message : "Không đặt lại được mật khẩu.");
    } finally {
      setRecoverBusy(false);
    }
  }

  return (
    <div className="login-page">
      <div className="login-page__glow" aria-hidden="true" />
      <ThemeToggle className="login-theme" />
      <div className="login-card">
        <div className="login-brand">
          <div className="login-logo" aria-hidden="true">
            <span>OX</span>
          </div>
          <div className="login-brand__text">
            <p className="login-brand__eyebrow">Digital QMS</p>
            <h1>Oxeyns Long An</h1>
            <p>Quản trị chất lượng nhà máy tinh dầu</p>
          </div>
        </div>

        <form className="login-form" onSubmit={submit}>
          {sessionExpired && (
            <p className="login-expired">Phiên đăng nhập đã hết hạn. Vui lòng đăng nhập lại.</p>
          )}
          {scanBatchHint && (
            <p className="login-scan-hint">
              Quét QR hộ chiếu lô <strong>{scanBatchHint}</strong> — vui lòng đăng nhập (mỗi lần quét đều hỏi lại, không
              dùng phiên cũ trên máy).
            </p>
          )}
          <label>
            Tên đăng nhập
            <input
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder="Nhập tên đăng nhập"
              autoComplete="username"
            />
          </label>
          <label>
            Mật khẩu
            <PasswordField
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Nhập mật khẩu"
              autoComplete="current-password"
            />
          </label>
          {error && <p className="login-error">{error}</p>}
          <button type="submit" className="login-submit" disabled={loading}>
            {loading ? "Đang đăng nhập…" : "Đăng nhập"}
          </button>
          <button type="button" className="login-forgot-toggle" onClick={moQuenMatKhau}>
            Quên mật khẩu?
          </button>
        </form>

        {forgotOpen && (
          <>
          <form className="login-forgot" onSubmit={(event) => void guiYeuCau(event)}>
            <p>
              Gửi lý do cho quản trị viên. Quản trị viên cũng có thể gửi yêu cầu cho quản trị viên khác. Khi được cấp
              mật khẩu mới, dùng mật khẩu đó để đăng nhập.
            </p>
            <label>
              Tên đăng nhập
              <input
                value={forgotUser}
                onChange={(event) => setForgotUser(event.target.value)}
                required
                autoComplete="username"
              />
            </label>
            <label>
              Lý do
              <textarea
                value={forgotReason}
                onChange={(event) => setForgotReason(event.target.value)}
                required
                minLength={5}
                maxLength={500}
                rows={3}
                placeholder="Ví dụ: quên mật khẩu sau khi nghỉ phép"
              />
            </label>
            {forgotErr && <p className="login-error">{forgotErr}</p>}
            {forgotMsg && <p className="login-ok">{forgotMsg}</p>}
            <button type="submit" disabled={forgotBusy}>
              {forgotBusy ? "Đang gửi…" : "Gửi yêu cầu"}
            </button>
          </form>
          <form className="login-forgot login-forgot-solo" onSubmit={(event) => void datLaiMotMinh(event)}>
            <p>
              Quản trị viên quên mật khẩu thì nhập Gmail hoặc số điện thoại đã lưu trong hồ sơ để đặt mật khẩu mới ngay.
            </p>
            <label>
              Gmail hoặc số điện thoại
              <input
                value={recoverContact}
                onChange={(event) => setRecoverContact(event.target.value)}
                required
                autoComplete="email"
                placeholder="ten@gmail.com hoặc 0901234567"
              />
            </label>
            <label>
              Mật khẩu mới
              <PasswordField
                value={recoverPassword}
                onChange={(event) => setRecoverPassword(event.target.value)}
                required
                minLength={6}
                autoComplete="new-password"
              />
            </label>
            <label>
              Xác nhận mật khẩu mới
              <PasswordField
                value={recoverConfirm}
                onChange={(event) => setRecoverConfirm(event.target.value)}
                required
                minLength={6}
                autoComplete="new-password"
              />
            </label>
            {recoverErr && <p className="login-error">{recoverErr}</p>}
            {recoverMsg && <p className="login-ok">{recoverMsg}</p>}
            <button type="submit" disabled={recoverBusy}>
              {recoverBusy ? "Đang đặt…" : "Đặt mật khẩu mới"}
            </button>
          </form>
          </>
        )}

        <details className="login-demo" open>
          <summary>Tài khoản dùng thử</summary>
          <p className="login-demo__hint">Bấm một vai trò để điền sẵn form</p>
          <div className="login-demo-list">
            {accounts.map((tk) => (
              <button
                key={tk.user}
                type="button"
                className={`login-demo-item${username === tk.user ? " active" : ""}`}
                onClick={() => chonTaiKhoan(tk.user, tk.pass)}
              >
                <span className="login-demo-role">{nhan(VAI_TRO, tk.role)}</span>
                <span className="login-demo-cred">
                  {tk.user} · {tk.pass}
                </span>
              </button>
            ))}
          </div>
        </details>
      </div>
    </div>
  );
}
