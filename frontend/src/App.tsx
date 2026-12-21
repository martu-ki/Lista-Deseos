import { useEffect, useState, type FormEvent } from "react";
import { QRCodeSVG } from "qrcode.react";
import { ArrowLeft, ShieldCheck } from "lucide-react";
import { api, ApiError, type User, type Step } from "./api";
import { Brand, Home } from "./Home";
import { Status } from "./Status";
type Enrollment = { secret: string; provisioning_uri: string };
type Session = { id: string; current: boolean; created_at: string };
const titles: Record<string, string> = {
  login: "Iniciar sesión",
  registro: "Crea tu cuenta",
  correo: "Revisa tu correo",
  verify: "Verifica tu correo",
  otp: "Verificación en dos pasos",
  recover: "Recuperar acceso",
  enable: "Activar doble factor",
  disable: "Desactivar doble factor",
  enroll: "Conecta tu autenticador",
  codes: "Guarda tus códigos",
  cuenta: "Mi cuenta",
  sessions: "Sesiones abiertas",
  admin: "Administración",
  remove: "Confirma la desactivación",
};
const page = () => location.hash.slice(1).split("=")[0] || "inicio";
export function App() {
  const [screen, show] = useState(page);
  const [user, setUser] = useState<User | null>(null);
  const [email, setEmail] = useState("");
  const [challenge, setChallenge] = useState("");
  const [setup, setSetup] = useState<Enrollment>();
  const [codes, setCodes] = useState<string[]>([]);
  const [sessions, setSessions] = useState<Session[]>([]);
  const [error, fail] = useState("");
  const [notice, say] = useState("");
  const [busy, setBusy] = useState(false);
  const [loaded, load] = useState(false);
  const home = !titles[screen];
  useEffect(() => {
    function navigate() {
      const target = page();
      show(target);
      fail("");
      say("");
      setCodes([]);
      setSetup(undefined);
      if (["como", "planes"].includes(target))
        requestAnimationFrame(() =>
          document.getElementById(target)?.scrollIntoView(),
        );
      else window.scrollTo(0, 0);
    }
    window.addEventListener("hashchange", navigate);
    api<User>("me")
      .then(setUser)
      .catch((e) => {
        if (e.status !== 401) fail("No se pudo comprobar la sesión.");
      })
      .finally(() => load(true));
    return () => window.removeEventListener("hashchange", navigate);
  }, []);
  const go = (name: string, message = "") => {
    history.replaceState(null, "", "#" + name);
    show(name);
    say(message);
    fail("");
    window.scrollTo(0, 0);
    if (name !== "codes") setCodes([]);
    if (name !== "enroll") setSetup(undefined);
  };
  async function run(task: () => Promise<void>) {
    if (busy) return;
    setBusy(true);
    fail("");
    say("");
    try {
      await task();
    } catch (e) {
      if (e instanceof ApiError) {
        if (e.code === "UNAUTHENTICATED") {
          setUser(null);
          go("login");
        }
        if (e.code === "UNVERIFIED") go("correo");
        fail(e.message);
      } else fail("No pudimos conectar. Vuelve a intentarlo.");
    } finally {
      setBusy(false);
    }
  }
  async function next(step: Step) {
    if (step.state === "AUTHENTICATED") {
      setUser(await api<User>("me"));
      go("cuenta");
      return;
    }
    setChallenge(step.challenge);
    if (step.state === "TOTP_REQUIRED") go("otp");
    else {
      setSetup(
        await api<Enrollment>("auth/totp/enroll", {
          challenge: step.challenge,
        }),
      );
      go("enroll");
    }
  }
  async function listSessions() {
    setSessions((await api<{ items: Session[] }>("sessions")).items);
    go("sessions");
  }
  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const values = Object.fromEntries(new FormData(event.currentTarget));
    const credentials = {
      email: user?.email || email.trim(),
      password: values.password,
    };
    void run(async () => {
      switch (screen) {
        case "registro":
          await api("auth/register", {
            ...credentials,
            username: values.username,
          });
          go("correo");
          break;
        case "correo":
          await api("auth/resend", { email });
          say("Si la cuenta está pendiente, recibirás un nuevo enlace.");
          break;
        case "verify":
          await api("auth/verify-email", { token: location.hash.slice(8) });
          go("login", "Correo verificado. Ya puedes entrar.");
          break;
        case "login":
          await next(await api<Step>("auth/login", credentials));
          break;
        case "enable":
          await next({
            ...(await api<{ challenge: string }>("me/totp/start", credentials)),
            state: "ENROLL_REQUIRED",
          });
          break;
        case "disable":
          setChallenge(
            (await api<{ challenge: string }>("me/reauth", credentials))
              .challenge,
          );
          go("remove");
          break;
        case "remove":
          await api("me/totp/disable", { challenge, code: values.code });
          setUser(null);
          go("login", "Doble factor desactivado. Inicia sesión de nuevo.");
          break;
        case "recover":
        case "otp":
          await next(
            await api<Step>(
              screen === "otp" ? "auth/totp/verify" : "auth/recover",
              { challenge, code: values.code },
            ),
          );
          break;
        case "enroll":
          setCodes(
            (
              await api<{ codes: string[] }>("auth/totp/confirm", {
                challenge,
                code: values.code,
              })
            ).codes,
          );
          setUser(null);
          go("codes");
          break;
      }
    });
  }
  if (screen === "diagnostico") return <Status />;
  if (home) return <Home signed={!!user} />;
  if (!loaded) return <main className="panel">Comprobando sesión…</main>;
  const labels: Record<string, string> = {
    registro: "Crear cuenta gratis",
    login: "Entrar",
    correo: "Reenviar enlace",
    verify: "Confirmar correo",
    enable: "Continuar",
    disable: "Continuar",
    remove: "Desactivar",
    enroll: "Activar y generar códigos",
    otp: "Verificar",
    recover: "Usar código",
  };
  const restart =
    (["enroll", "otp", "recover", "remove"].includes(screen) && !challenge) ||
    (screen === "codes" && !codes.length) ||
    (!user &&
      ["cuenta", "admin", "enable", "disable", "sessions"].includes(screen));
  return (
    <>
      <header className="wrap">
        <Brand />
        <a className="back" href="#inicio">
          <ArrowLeft size={17} />
          Inicio
        </a>
      </header>
      <main className="panel">
        <ShieldCheck size={32} />
        <h2>{titles[screen]}</h2>
        {error && <p role="alert">{error}</p>}
        {notice && <p role="status">{notice}</p>}
        {restart ? (
          <a href={user ? "#cuenta" : "#login"}>
            Volver a {user ? "mi cuenta" : "iniciar sesión"}
          </a>
        ) : user && ["login", "registro"].includes(screen) ? (
          <a href="#cuenta">Ir a mi cuenta</a>
        ) : (
          <>
            {screen === "cuenta" && user && (
              <>
                <h3>Hola, @{user.username}</h3>
                <p>{user.email}</p>
                <p>
                  {user.role === "ADMIN"
                    ? "Administrador"
                    : "Cliente · Plan GRATIS"}
                </p>
                <p>
                  Doble factor {user.totp_enabled ? "activado" : "desactivado"}
                </p>
                {user.role === "ADMIN" ? (
                  <button
                    onClick={() =>
                      run(async () => {
                        await api("admin/session");
                        go("admin");
                      })
                    }
                  >
                    Acceder como administrador
                  </button>
                ) : (
                  <a href={user.totp_enabled ? "#disable" : "#enable"}>
                    {user.totp_enabled ? "Desactivar" : "Activar"} doble factor
                  </a>
                )}
                <button onClick={() => run(listSessions)}>
                  Ver sesiones abiertas
                </button>
                <button
                  className="btn"
                  onClick={() =>
                    run(async () => {
                      await api("auth/logout", {});
                      setUser(null);
                      setEmail("");
                      go("login", "Has cerrado sesión.");
                    })
                  }
                >
                  Cerrar sesión
                </button>
              </>
            )}
            {screen === "admin" && user?.role === "ADMIN" && (
              <p>
                Acceso verificado con doble factor. La gestión de usuarios
                estará disponible en una próxima fase.
              </p>
            )}
            {screen === "sessions" &&
              sessions.map((s) => (
                <p key={s.id}>
                  {new Date(s.created_at).toLocaleString()}{" "}
                  {s.current ? (
                    "· Actual"
                  ) : (
                    <button
                      onClick={() =>
                        run(async () => {
                          await api("sessions/" + s.id, undefined, "DELETE");
                          await listSessions();
                        })
                      }
                    >
                      Cerrar esta sesión
                    </button>
                  )}
                </p>
              ))}
            {screen === "correo" && (
              <p>
                Abre el enlace que enviamos a tu correo. Caduca en 24 horas. En
                desarrollo local, busca el último mensaje en la carpeta
                .local-mail del proyecto.
              </p>
            )}
            {screen === "verify" && (
              <p>
                Confirma que esta dirección de correo es tuya para habilitar tu
                cuenta.
              </p>
            )}
            {screen === "otp" && (
              <p>
                Introduce el código vigente de tu aplicación de autenticación.
                Si acabas de configurar el doble factor, espera al siguiente
                código.
              </p>
            )}
            {screen === "recover" && (
              <p>
                Usa un código de recuperación para vincular un nuevo
                autenticador.
              </p>
            )}
            {screen === "enroll" && setup && (
              <>
                <p>
                  Escanea el QR con tu aplicación de autenticación o introduce
                  la clave manualmente.
                </p>
                <QRCodeSVG
                  value={setup.provisioning_uri}
                  size={180}
                  marginSize={4}
                />
                <code>{setup.secret}</code>
              </>
            )}
            {screen === "codes" && (
              <>
                <p>
                  Guarda estos diez códigos en un lugar seguro. Cada uno sirve
                  una vez y solo se muestran ahora.
                </p>
                <div className="codes">
                  {codes.map((c) => (
                    <code key={c}>{c}</code>
                  ))}
                </div>
                <button className="btn" onClick={() => go("login")}>
                  Ya los guardé. Iniciar sesión
                </button>
              </>
            )}
            {labels[screen] && (
              <form key={screen} onSubmit={submit}>
                {screen === "registro" && (
                  <label>
                    Nombre de usuario
                    <input
                      name="username"
                      autoComplete="username"
                      required
                      maxLength={50}
                    />
                  </label>
                )}
                {["login", "registro", "correo"].includes(screen) && (
                  <label>
                    Correo electrónico
                    <input
                      type="email"
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                      required
                      autoComplete="email"
                    />
                  </label>
                )}
                {["login", "registro", "enable", "disable"].includes(
                  screen,
                ) && (
                  <label>
                    Contraseña
                    <input
                      name="password"
                      type="password"
                      autoComplete={
                        screen === "registro"
                          ? "new-password"
                          : "current-password"
                      }
                      required
                      minLength={screen === "registro" ? 12 : 1}
                      maxLength={256}
                    />
                    {screen === "registro" && (
                      <small>Usa al menos 12 caracteres.</small>
                    )}
                  </label>
                )}
                {["otp", "recover", "enroll", "remove"].includes(screen) && (
                  <label>
                    {screen === "recover"
                      ? "Código de recuperación"
                      : "Código de 6 dígitos"}
                    <input
                      name="code"
                      required
                      autoComplete="one-time-code"
                      inputMode={screen === "recover" ? "text" : "numeric"}
                      pattern={screen === "recover" ? undefined : "[0-9]{6}"}
                    />
                  </label>
                )}
                <button disabled={busy} className="btn">
                  {busy ? "Un momento…" : labels[screen]}
                </button>
              </form>
            )}
            {screen === "otp" && (
              <button onClick={() => go("recover")}>
                Usar un código de recuperación
              </button>
            )}
            {screen === "login" && (
              <>
                <a href="#registro">Crear cuenta gratis</a>
                <a href="#correo">Reenviar verificación</a>
              </>
            )}
            {["registro", "correo", "verify", "recover", "otp"].includes(
              screen,
            ) && <a href="#login">Volver al inicio de sesión</a>}
            {user && screen !== "cuenta" && (
              <a href="#cuenta">Volver a mi cuenta</a>
            )}
          </>
        )}
      </main>
    </>
  );
}
