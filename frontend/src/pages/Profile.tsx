import { useRef, useState } from "react";
import {
  changePassword,
  updateMe,
  uploadAvatar,
  type User,
} from "../api";
import PasswordField from "../components/PasswordField";
import AlertBanner from "../components/ui/AlertBanner";
import PageHeader from "../components/ui/PageHeader";
import { nhan, VAI_TRO } from "../labels";

type Props = {
  user: User;
  onUserChange: (user: User) => void;
};

async function shrinkAvatar(file: File): Promise<File> {
  let bitmap: ImageBitmap;
  try {
    bitmap = await createImageBitmap(file);
  } catch {
    throw new Error("Không đọc được ảnh này. Hãy chọn file JPG hoặc PNG.");
  }
  const maxSide = 512;
  const scale = Math.min(1, maxSide / Math.max(bitmap.width, bitmap.height));
  const width = Math.max(1, Math.round(bitmap.width * scale));
  const height = Math.max(1, Math.round(bitmap.height * scale));
  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext("2d");
  if (!ctx) {
    bitmap.close();
    throw new Error("Không xử lý được ảnh trên máy này.");
  }
  ctx.drawImage(bitmap, 0, 0, width, height);
  bitmap.close();
  const blob = await new Promise<Blob | null>((resolve) => canvas.toBlob(resolve, "image/jpeg", 0.85));
  if (!blob) throw new Error("Không xử lý được ảnh trên máy này.");
  return new File([blob], "avatar.jpg", { type: "image/jpeg" });
}

export default function Profile({ user, onUserChange }: Props) {
  const [fullName, setFullName] = useState(user.full_name);
  const [email, setEmail] = useState(user.email ?? "");
  const [phone, setPhone] = useState(user.phone ?? "");
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [busy, setBusy] = useState<"profile" | "password" | "avatar" | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [msg, setMsg] = useState<string | null>(null);
  const fileRef = useRef<HTMLInputElement>(null);

  async function saveProfile(event: React.FormEvent) {
    event.preventDefault();
    setErr(null);
    setMsg(null);
    const name = fullName.trim();
    if (!name) {
      setErr("Họ tên không được để trống.");
      return;
    }
    if (user.role === "admin" && (!email.trim() || !phone.trim())) {
      setErr("Quản trị viên phải nhập cả Gmail và số điện thoại.");
      return;
    }
    setBusy("profile");
    try {
      const updated = await updateMe({
        full_name: name,
        email: email.trim(),
        phone: phone.trim(),
      });
      onUserChange(updated);
      setEmail(updated.email ?? "");
      setPhone(updated.phone ?? "");
      setMsg("Đã cập nhật hồ sơ.");
    } catch (error) {
      setErr(error instanceof Error ? error.message : "Không thể cập nhật hồ sơ.");
    } finally {
      setBusy(null);
    }
  }

  async function savePassword(event: React.FormEvent) {
    event.preventDefault();
    setErr(null);
    setMsg(null);
    if (newPassword.length < 6) {
      setErr("Mật khẩu mới phải có ít nhất 6 ký tự.");
      return;
    }
    if (newPassword !== confirmPassword) {
      setErr("Xác nhận mật khẩu không khớp.");
      return;
    }
    setBusy("password");
    try {
      await changePassword(currentPassword, newPassword);
      setCurrentPassword("");
      setNewPassword("");
      setConfirmPassword("");
      setMsg("Đã đổi mật khẩu. Lần sau đăng nhập bằng mật khẩu mới.");
    } catch (error) {
      setErr(error instanceof Error ? error.message : "Không thể đổi mật khẩu.");
    } finally {
      setBusy(null);
    }
  }

  async function onAvatarSelected(event: React.ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    event.target.value = "";
    if (!file) return;
    setErr(null);
    setMsg(null);
    setBusy("avatar");
    try {
      const updated = await uploadAvatar(await shrinkAvatar(file));
      onUserChange(updated);
      setMsg("Đã cập nhật ảnh đại diện.");
    } catch (error) {
      setErr(error instanceof Error ? error.message : "Không thể tải ảnh đại diện.");
    } finally {
      setBusy(null);
    }
  }

  const initial = (user.full_name || user.username || "?").trim().charAt(0).toLocaleUpperCase("vi");

  return (
    <div className="page-shell profile-page">
      <PageHeader
        title="Hồ sơ của tôi"
        description="Xem thông tin tài khoản, đổi họ tên và mật khẩu."
      />

      {err && (
        <AlertBanner tone="danger" title="Không thể lưu" onClose={() => setErr(null)}>
          {err}
        </AlertBanner>
      )}
      {msg && (
        <AlertBanner tone="success" title="Thành công" onClose={() => setMsg(null)}>
          {msg}
        </AlertBanner>
      )}

      <div className="profile-layout">
        <section className="card profile-card">
          <div className="profile-identity">
            <button
              type="button"
              className="profile-avatar"
              onClick={() => fileRef.current?.click()}
              disabled={busy === "avatar"}
              aria-label="Đổi ảnh đại diện"
            >
              {user.avatar_url ? (
                <img src={user.avatar_url} alt="" />
              ) : (
                <span aria-hidden="true">{initial}</span>
              )}
            </button>
            <input
              ref={fileRef}
              type="file"
              accept="image/jpeg,image/png,image/webp,image/*"
              hidden
              onChange={(event) => void onAvatarSelected(event)}
            />
            <div>
              <strong>{user.full_name}</strong>
              <p>
                @{user.username} · {nhan(VAI_TRO, user.role)}
              </p>
              <button
                type="button"
                className="secondary"
                disabled={!!busy}
                onClick={() => fileRef.current?.click()}
              >
                {busy === "avatar" ? "Đang tải…" : "Đổi ảnh đại diện"}
              </button>
            </div>
          </div>

          <form className="form" onSubmit={(event) => void saveProfile(event)}>
            <label>
              Họ và tên
              <input
                value={fullName}
                onChange={(event) => setFullName(event.target.value)}
                required
                autoComplete="name"
              />
            </label>
            <label>
              Tên đăng nhập
              <input value={user.username} disabled readOnly />
            </label>
            <label>
              Vai trò
              <input value={nhan(VAI_TRO, user.role)} disabled readOnly />
            </label>
            <label>
              Gmail
              <input
                type="email"
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                autoComplete="email"
                placeholder="ten@gmail.com"
                required={user.role === "admin"}
              />
            </label>
            <label>
              Số điện thoại
              <input
                value={phone}
                onChange={(event) => setPhone(event.target.value)}
                autoComplete="tel"
                placeholder="0901234567"
                required={user.role === "admin"}
              />
            </label>
            {user.role === "admin" && (
              <p className="profile-recovery-hint">
                Bắt buộc lưu cả Gmail và số điện thoại. Quên mật khẩu thì nhập một trong hai thông tin này để đặt mật
                khẩu mới, hoặc gửi yêu cầu cho quản trị viên khác.
              </p>
            )}
            <div className="form-actions">
              <button type="submit" disabled={busy === "profile"}>
                {busy === "profile" ? "Đang lưu…" : "Lưu hồ sơ"}
              </button>
            </div>
          </form>
        </section>

        <section className="card profile-card">
          <h2>Đổi mật khẩu</h2>
          <form className="form" onSubmit={(event) => void savePassword(event)}>
            <label>
              Mật khẩu hiện tại
              <PasswordField
                value={currentPassword}
                onChange={(event) => setCurrentPassword(event.target.value)}
                required
                autoComplete="current-password"
              />
            </label>
            <label>
              Mật khẩu mới
              <PasswordField
                value={newPassword}
                onChange={(event) => setNewPassword(event.target.value)}
                required
                minLength={6}
                autoComplete="new-password"
              />
            </label>
            <label>
              Xác nhận mật khẩu mới
              <PasswordField
                value={confirmPassword}
                onChange={(event) => setConfirmPassword(event.target.value)}
                required
                minLength={6}
                autoComplete="new-password"
              />
            </label>
            <div className="form-actions">
              <button type="submit" disabled={busy === "password"}>
                {busy === "password" ? "Đang đổi…" : "Đổi mật khẩu"}
              </button>
            </div>
          </form>
        </section>
      </div>
    </div>
  );
}
