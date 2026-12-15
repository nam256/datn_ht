import { useCallback, useEffect, useState } from "react";
import { useLiveReload } from "../liveReload";
import {
  createUser,
  deleteUser,
  dismissPasswordRequest,
  fulfillPasswordRequest,
  getPasswordRequests,
  getUsers,
  updateUser,
  type AdminUser,
  type PasswordResetRequest,
  type User,
} from "../api";
import PasswordField from "../components/PasswordField";
import AlertBanner from "../components/ui/AlertBanner";
import EmptyState from "../components/ui/EmptyState";
import PageHeader from "../components/ui/PageHeader";
import { nhan, VAI_TRO } from "../labels";

type Props = { user: User };

const ROLE_OPTIONS = Object.keys(VAI_TRO);

export default function Users({ user }: Props) {
  const [rows, setRows] = useState<AdminUser[]>([]);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const [msg, setMsg] = useState<string | null>(null);
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [fullName, setFullName] = useState("");
  const [role, setRole] = useState("thu_kho");
  const [requests, setRequests] = useState<PasswordResetRequest[]>([]);
  const [newPasswords, setNewPasswords] = useState<Record<number, string>>({});

  const load = useCallback(async () => {
    setLoading(true);
    setErr(null);
    try {
      const [accounts, pending] = await Promise.all([getUsers(), getPasswordRequests()]);
      setRows(accounts);
      setRequests(pending);
    } catch (error) {
      setErr(error instanceof Error ? error.message : "Không thể tải danh sách tài khoản.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);
  useLiveReload(["/users"], () => void load());

  if (user.role !== "admin") {
    return (
      <div className="page-shell users-page">
        <PageHeader title="Quản lý tài khoản" />
        <AlertBanner tone="warning">Chỉ quản trị viên mới được quản lý tài khoản.</AlertBanner>
      </div>
    );
  }

  async function onCreate(event: React.FormEvent) {
    event.preventDefault();
    setErr(null);
    setMsg(null);
    setBusy(true);
    try {
      await createUser({
        username: username.trim(),
        password,
        full_name: fullName.trim(),
        role,
      });
      setUsername("");
      setPassword("");
      setFullName("");
      setRole("thu_kho");
      setMsg("Đã tạo tài khoản mới.");
      await load();
    } catch (error) {
      setErr(error instanceof Error ? error.message : "Không thể tạo tài khoản.");
    } finally {
      setBusy(false);
    }
  }

  async function toggleActive(row: AdminUser) {
    setErr(null);
    setMsg(null);
    setBusy(true);
    try {
      await updateUser(row.id, { is_active: !row.is_active });
      setMsg(row.is_active ? `Đã khóa ${row.username}.` : `Đã mở lại ${row.username}.`);
      await load();
    } catch (error) {
      setErr(error instanceof Error ? error.message : "Không thể cập nhật tài khoản.");
    } finally {
      setBusy(false);
    }
  }

  async function changeRole(row: AdminUser, nextRole: string) {
    if (nextRole === row.role) return;
    setErr(null);
    setMsg(null);
    setBusy(true);
    try {
      await updateUser(row.id, { role: nextRole });
      setMsg(`Đã đổi vai trò ${row.username}.`);
      await load();
    } catch (error) {
      setErr(error instanceof Error ? error.message : "Không thể đổi vai trò.");
    } finally {
      setBusy(false);
    }
  }

  async function capLai(row: PasswordResetRequest) {
    const next = (newPasswords[row.id] ?? "").trim();
    if (next.length < 6) {
      setErr("Mật khẩu mới cần ít nhất 6 ký tự.");
      setMsg(null);
      return;
    }
    setErr(null);
    setMsg(null);
    setBusy(true);
    try {
      await fulfillPasswordRequest(row.id, next);
      setNewPasswords((current) => {
        const copy = { ...current };
        delete copy[row.id];
        return copy;
      });
      setMsg(`Đã cấp lại mật khẩu cho ${row.username}. Mật khẩu mới: ${next}`);
      await load();
    } catch (error) {
      setErr(error instanceof Error ? error.message : "Không thể cấp lại mật khẩu.");
    } finally {
      setBusy(false);
    }
  }

  async function boQua(row: PasswordResetRequest) {
    setErr(null);
    setMsg(null);
    setBusy(true);
    try {
      await dismissPasswordRequest(row.id);
      setMsg(`Đã bỏ qua yêu cầu của ${row.username}.`);
      await load();
    } catch (error) {
      setErr(error instanceof Error ? error.message : "Không thể bỏ qua yêu cầu.");
    } finally {
      setBusy(false);
    }
  }

  async function removeAccount(row: AdminUser) {
    setErr(null);
    setMsg(null);
    setBusy(true);
    try {
      await deleteUser(row.id);
      setMsg(`Đã xóa tài khoản ${row.username}.`);
      await load();
    } catch (error) {
      setErr(error instanceof Error ? error.message : "Không thể xóa tài khoản.");
    } finally {
      setBusy(false);
    }
  }
  return (
    <div className="page-shell users-page">
      <PageHeader
        title="Quản lý tài khoản"
        description="Phòng ban quên mật khẩu thì gửi yêu cầu kèm lý do. Quản trị viên cấp lại tại đây."
      />

      {err && (
        <AlertBanner tone="danger" title="Lỗi" onClose={() => setErr(null)}>
          {err}
        </AlertBanner>
      )}
      {msg && (
        <AlertBanner tone="success" title="Thành công" onClose={() => setMsg(null)}>
          {msg}
        </AlertBanner>
      )}

      <section className="card password-requests">
        <h2>Yêu cầu cấp lại mật khẩu ({requests.length})</h2>
        <p className="password-requests__hint">
          Mỗi yêu cầu có tên đăng nhập và lý do. Cấp mật khẩu mới rồi báo lại cho người đó.
        </p>
        {!loading && requests.length === 0 && <p className="password-requests__empty">Chưa có yêu cầu.</p>}
        {requests.map((row) => (
          <article key={row.id} className="password-request">
            <div>
              <strong>{row.full_name}</strong>
              <span className="password-request__meta">
                {" "}
                @{row.username} · {nhan(VAI_TRO, row.role)}
                {row.is_active ? "" : " · Đã khóa"}
                {" · "}
                {new Date(row.created_at).toLocaleString("vi-VN")}
              </span>
            </div>
            <p className="password-request__reason">{row.reason}</p>
            <div className="password-request__actions">
              <label>
                Mật khẩu mới
                <PasswordField
                  value={newPasswords[row.id] ?? ""}
                  onChange={(event) =>
                    setNewPasswords((current) => ({ ...current, [row.id]: event.target.value }))
                  }
                  minLength={6}
                  autoComplete="new-password"
                />
              </label>
              <button type="button" disabled={busy} onClick={() => void capLai(row)}>
                Cấp lại
              </button>
              <button type="button" className="secondary" disabled={busy} onClick={() => void boQua(row)}>
                Bỏ qua
              </button>
            </div>
          </article>
        ))}
      </section>

      <div className="users-layout">
        <section className="card users-create">
          <h2>Tạo tài khoản</h2>
          <form className="form" onSubmit={(event) => void onCreate(event)}>
            <label>
              Tên đăng nhập
              <input
                value={username}
                onChange={(event) => setUsername(event.target.value)}
                required
                minLength={3}
                autoComplete="off"
              />
            </label>
            <label>
              Mật khẩu tạm
              <PasswordField
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                required
                minLength={6}
                autoComplete="new-password"
              />
            </label>
            <label>
              Họ và tên
              <input
                value={fullName}
                onChange={(event) => setFullName(event.target.value)}
                required
              />
            </label>
            <label>
              Vai trò
              <select value={role} onChange={(event) => setRole(event.target.value)}>
                {ROLE_OPTIONS.map((key) => (
                  <option key={key} value={key}>
                    {nhan(VAI_TRO, key)}
                  </option>
                ))}
              </select>
            </label>
            <div className="form-actions">
              <button type="submit" disabled={busy}>
                {busy ? "Đang tạo…" : "Tạo tài khoản"}
              </button>
            </div>
          </form>
        </section>

        <section className="card users-list">
          <h2>Danh sách ({rows.length})</h2>
          {loading && <p className="loading-state">Đang tải…</p>}
          {!loading && rows.length === 0 && (
            <EmptyState title="Chưa có tài khoản" description="Tạo tài khoản đầu tiên ở form bên cạnh." />
          )}
          {!loading && rows.length > 0 && (
            <div className="users-table-wrap">
              <table className="table">
                <thead>
                  <tr>
                    <th>Người dùng</th>
                    <th>Vai trò</th>
                    <th>Trạng thái</th>
                    <th>Thao tác</th>
                  </tr>
                </thead>
                <tbody>
                  {rows.map((row) => (
                    <tr key={row.id} className={row.is_active ? undefined : "users-row--inactive"}>
                      <td>
                        <strong>{row.full_name}</strong>
                        <div className="users-username">@{row.username}</div>
                      </td>
                      <td>
                        <select
                          value={row.role}
                          disabled={busy || row.id === user.id}
                          onChange={(event) => void changeRole(row, event.target.value)}
                          aria-label={`Vai trò ${row.username}`}
                        >
                          {ROLE_OPTIONS.map((key) => (
                            <option key={key} value={key}>
                              {nhan(VAI_TRO, key)}
                            </option>
                          ))}
                        </select>
                      </td>
                      <td>{row.is_active ? "Đang hoạt động" : "Đã khóa"}</td>
                      <td>
                        <div className="users-row-actions">
                          <button
                            type="button"
                            className="secondary"
                            disabled={busy || row.id === user.id}
                            onClick={() => void toggleActive(row)}
                          >
                            {row.is_active ? "Khóa" : "Mở khóa"}
                          </button>
                          <button
                            type="button"
                            className="users-delete"
                            disabled={busy || row.id === user.id}
                            onClick={() => void removeAccount(row)}
                          >
                            Xóa
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
