import { Navigate, Route, Routes, useLocation, useNavigate } from "react-router-dom";
import { useEffect, useState } from "react";
import { getMe, login, type User } from "./api";
import { clearStoredToken, isStoredTokenValid, saveStoredToken } from "./auth";
import Layout from "./Layout";
import Dashboard from "./pages/Dashboard";
import Inventory from "./pages/Inventory";
import StockIn from "./pages/StockIn";
import StockOut from "./pages/StockOut";
import Production from "./pages/Production";
import Lab from "./pages/Lab";
import Trace from "./pages/Trace";
import PurchaseRequests from "./pages/PurchaseRequests";
import Audit from "./pages/Audit";
import Haccp from "./pages/Haccp";
import Reports from "./pages/Reports";
import Login from "./pages/Login";
import QualityRelease from "./pages/QualityRelease";
import Capa from "./pages/Capa";
import Profile from "./pages/Profile";
import Users from "./pages/Users";
import { ErrorBoundary } from "./components/ui/ErrorBoundary";
import AssistantWidget from "./components/AssistantWidget";
import { clearAssistantThread } from "./assistantThread";

const QR_FRESH_LOGIN_KEY = "oxeyns.qr.freshLogin";

function isQrScanPath(pathname: string, search: string) {
  if (pathname !== "/trace") return false;
  return new URLSearchParams(search).get("view") === "scan";
}

export default function App() {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [sessionExpired, setSessionExpired] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();

  useEffect(() => {
    const openingQrScan = isQrScanPath(window.location.pathname, window.location.search);
    const freshQrLogin = sessionStorage.getItem(QR_FRESH_LOGIN_KEY) === "1";

    // Mở bằng quét QR: bỏ phiên cũ, bắt đăng nhập lại (trừ khi vừa login xong)
    if (openingQrScan && !freshQrLogin) {
      clearStoredToken();
      sessionStorage.setItem(
        "oxeyns.returnTo",
        `${window.location.pathname}${window.location.search}`,
      );
      setLoading(false);
      return;
    }
    if (openingQrScan && freshQrLogin) {
      sessionStorage.removeItem(QR_FRESH_LOGIN_KEY);
    }

    if (!isStoredTokenValid()) {
      clearStoredToken();
      setLoading(false);
      return;
    }
    getMe()
      .then(setUser)
      .catch(() => clearStoredToken())
      .finally(() => setLoading(false));
  }, []);

  // Đang dùng app rồi mở link QR (cùng tab): cũng buộc đăng nhập lại
  useEffect(() => {
    if (loading) return;
    if (!isQrScanPath(location.pathname, location.search)) return;
    if (sessionStorage.getItem(QR_FRESH_LOGIN_KEY) === "1") {
      sessionStorage.removeItem(QR_FRESH_LOGIN_KEY);
      return;
    }
    if (!user && !isStoredTokenValid()) return;
    clearStoredToken();
    sessionStorage.setItem("oxeyns.returnTo", `${location.pathname}${location.search}`);
    setUser(null);
  }, [loading, location.pathname, location.search, user]);

  useEffect(() => {
    function onExpired() {
      setUser(null);
      setSessionExpired(true);
      navigate("/login", { replace: true });
    }
    window.addEventListener("auth:expired", onExpired);
    return () => window.removeEventListener("auth:expired", onExpired);
  }, [navigate]);

  async function handleLogin(username: string, password: string) {
    const { access_token } = await login(username, password);
    saveStoredToken(access_token);
    const me = await getMe();
    setUser(me);
    setSessionExpired(false);
    const adminNeedsContact = me.role === "admin" && (!me.email || !me.phone);
    const fromState = (location.state as { from?: { pathname?: string; search?: string } } | null)?.from;
    const saved = sessionStorage.getItem("oxeyns.returnTo");
    sessionStorage.removeItem("oxeyns.returnTo");
    const target = adminNeedsContact
      ? "/profile"
      : fromState?.pathname
        ? `${fromState.pathname}${fromState.search || ""}`
        : saved && saved.startsWith("/")
          ? saved
          : "/";
    if (target.includes("view=scan")) {
      sessionStorage.setItem(QR_FRESH_LOGIN_KEY, "1");
    }
    navigate(target, { replace: true });
  }

  function logout() {
    if (user) clearAssistantThread(user.username);
    clearStoredToken();
    setUser(null);
    setSessionExpired(false);
    navigate("/login");
  }

  if (loading) return <p style={{ padding: "2rem" }}>Đang tải...</p>;

  const adminNeedsContact = Boolean(user && user.role === "admin" && (!user.email || !user.phone));

  if (!user) {
    const returnPath = `${location.pathname}${location.search}`;
    if (location.pathname !== "/login" && returnPath !== "/" && returnPath.startsWith("/")) {
      sessionStorage.setItem("oxeyns.returnTo", returnPath);
    }
    return (
      <ErrorBoundary key={location.pathname}>
        <Routes>
          <Route
            path="/login"
            element={<Login onLogin={handleLogin} sessionExpired={sessionExpired || Boolean(location.state?.expired)} />}
          />
          <Route
            path="*"
            element={<Navigate to="/login" replace state={{ from: location, expired: sessionExpired }} />}
          />
        </Routes>
      </ErrorBoundary>
    );
  }

  return (
    <Layout user={user} onLogout={logout} profileOnly={adminNeedsContact}>
      <ErrorBoundary key={location.pathname}>
        <Routes>
          <Route path="/profile" element={<Profile user={user} onUserChange={setUser} />} />
          {adminNeedsContact ? (
            <Route path="*" element={<Navigate to="/profile" replace />} />
          ) : (
            <>
          <Route path="/" element={<Dashboard />} />
          <Route path="/inventory" element={<Inventory user={user} />} />
          <Route path="/stock-in" element={<StockIn />} />
          <Route path="/stock-out" element={<StockOut user={user} />} />
          <Route path="/production" element={<Production user={user} />} />
          <Route path="/lab" element={<Lab user={user} />} />
          <Route path="/quality" element={<QualityRelease user={user} />} />
          <Route path="/capa" element={<Capa user={user} />} />
          <Route path="/trace" element={<Trace user={user} />} />
          <Route path="/purchase" element={<PurchaseRequests user={user} />} />
          <Route path="/audit" element={<Audit user={user} />} />
          <Route path="/haccp" element={<Haccp />} />
          <Route path="/reports" element={<Reports />} />
          <Route path="/users" element={<Users user={user} />} />
          <Route path="*" element={<Navigate to="/" replace />} />
            </>
          )}
        </Routes>
      </ErrorBoundary>
      {adminNeedsContact ? null : <AssistantWidget username={user.username} />}
    </Layout>
  );
}
