import { useEffect, useRef, useState, type FormEvent } from "react";
import {
  Heart,
  Gift,
  Camera,
  Crown,
  Check,
  Eye,
  EyeOff,
  LockKeyhole,
  LogOut,
  ShieldCheck,
  UserRound,
  UsersRound,
  Trash2,
  ChevronRight,
} from "lucide-react";
import { api, ApiError, type User, type Access } from "./api";
import { Preferences } from "./Preferences";
import { Contacts } from "./Contacts";
import { Lists } from "./Lists";
import { MyPlan } from "./Plans";
import { Brand } from "./Home";
import "./profile.css";

type Props = {
  user: User;
  screen: string;
  setUser: (user: User) => void;
  onExpired: (message: string) => void;
  onSessions: () => Promise<void>;
  onAdmin: () => void;
};
type Contact = { id: string; username: string };
type Run = (task: () => Promise<void>, message?: string) => void;
const tabs = [
  ["cuenta", "Perfil personal", UserRound],
  ["listas", "Mis listas", Gift],
  ["preferencias", "Preferencias", Heart],
  ["contactos", "Contactos", UsersRound],
  ["privacidad", "Privacidad", Eye],
  ["seguridad", "Seguridad", ShieldCheck],
  ["suscripcion", "Mi plan", Crown],
] as const;
const choices = [
  ["PRIVATE", "Solo yo", LockKeyhole],
  ["CONTACTS", "Mis contactos", UsersRound],
  ["SELECTED_CONTACTS", "Elegir contactos", Check],
] as const;

function Audience({
  name,
  field,
  initial,
  contacts,
  save,
}: {
  name: string;
  field: string;
  initial: Access;
  contacts: Contact[];
  save: (value: Access) => void;
}) {
  const [value, set] = useState(initial);
  const selected = value.visibility === "SELECTED_CONTACTS";
  return (
    <section className="pane">
      <h3>{name}</h3>
      <div className="choices">
        {choices.map(([mode, title, Icon]) => (
          <label key={mode}>
            <input
              type="radio"
              name={field}
              checked={value.visibility === mode}
              onChange={() =>
                set({
                  visibility: mode,
                  recipients:
                    mode === initial.visibility ? initial.recipients : [],
                })
              }
            />
            <Icon size={17} />
            {title}
          </label>
        ))}
      </div>
      {selected && (
        <div className="contacts">
          {contacts.length ? (
            contacts.map((c) => (
              <label key={c.id}>
                <input
                  type="checkbox"
                  checked={value.recipients.includes(c.id)}
                  onChange={(e) =>
                    set({
                      ...value,
                      recipients: e.target.checked
                        ? [...value.recipients, c.id]
                        : value.recipients.filter((id) => id !== c.id),
                    })
                  }
                />
                @{c.username}
              </label>
            ))
          ) : (
            <p>
              Aún no tienes contactos aceptados. Puedes mantener este dato
              privado.
            </p>
          )}
        </div>
      )}
      <button
        type="button"
        className="btn"
        disabled={
          (selected && !value.recipients.length) ||
          JSON.stringify(value) === JSON.stringify(initial)
        }
        onClick={() => save(value)}
      >
        Guardar visibilidad de {name.toLowerCase()}
      </button>
    </section>
  );
}

function Password({ change }: { change: (body: object) => void }) {
  const [see, toggle] = useState(false);
  const [error, warn] = useState("");
  function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const { current_password, new_password, confirmation } = Object.fromEntries(
      new FormData(e.currentTarget),
    );
    if (new_password !== confirmation) {
      warn("Las contraseñas nuevas no coinciden.");
      return;
    }
    warn("");
    change({ current_password, new_password });
  }
  return (
    <form className="pane" onSubmit={submit}>
      <h3>Cambiar contraseña</h3>
      <p>
        Usa al menos 12 caracteres. Se cerrarán todas las sesiones y recibirás
        un aviso por correo.
      </p>
      {[
        ["current_password", "Contraseña actual"],
        ["new_password", "Nueva contraseña"],
        ["confirmation", "Repetir contraseña nueva"],
      ].map(([name, label]) => (
        <label key={name}>
          {label}
          <input
            name={name}
            required
            type={see ? "text" : "password"}
            minLength={name === "current_password" ? 1 : 12}
            maxLength={256}
            autoComplete={
              name === "current_password" ? "current-password" : "new-password"
            }
          />
        </label>
      ))}
      <button
        type="button"
        className="text-action"
        onClick={() => toggle(!see)}
      >
        {see ? <EyeOff size={17} /> : <Eye size={17} />}
        {see ? "Ocultar" : "Mostrar"} contraseñas
      </button>
      {error && <p role="alert">{error}</p>}
      <button className="btn">Cambiar contraseña</button>
    </form>
  );
}

function Photograph({
  user,
  run,
  setUser,
}: {
  user: User;
  run: Run;
  setUser: Props["setUser"];
}) {
  const file = useRef<HTMLInputElement>(null);
  const [pending, setFile] = useState<File>();
  const [preview, setPreview] = useState("");
  const [revision, revise] = useState(0);
  const [remove, ask] = useState(false);
  const [error, warn] = useState("");
  useEffect(() => {
    if (!pending) {
      setPreview("");
      return;
    }
    const url = URL.createObjectURL(pending);
    setPreview(url);
    return () => URL.revokeObjectURL(url);
  }, [pending]);
  const image = preview || (user.photo ? user.photo + "?v=" + revision : "");
  const initials = user.display_name
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((s) => s[0])
    .join("")
    .toUpperCase();
  return (
    <section className="pane photo">
      <div className="portrait">
        {image ? <img alt="Foto de perfil" src={image} /> : initials}
      </div>
      <div>
        <h3>Foto de perfil</h3>
        <p>JPG, PNG o WebP · Hasta 5 MB</p>
        <input
          type="file"
          ref={file}
          accept="image/png,image/jpeg,image/webp"
          hidden
          aria-label="Seleccionar fotografía"
          onChange={(e) => {
            const chosen = e.target.files?.[0];
            e.target.value = "";
            if (!chosen) return;
            ask(false);
            warn("");
            setFile(undefined);
            if (
              chosen.size > 5 * 1024 * 1024 ||
              !["image/png", "image/jpeg", "image/webp"].includes(chosen.type)
            ) {
              warn("Elige un archivo JPG, PNG o WebP de hasta 5 MB.");
              return;
            }
            setFile(chosen);
          }}
        />
        <div className="tools">
          {pending ? (
            <>
              <button
                className="text-action"
                onClick={() =>
                  run(async () => {
                    const body = new FormData();
                    body.set("file", pending);
                    const result = await api<User>("me/photo", body);
                    setUser(result);
                    revise((n) => n + 1);
                    setFile(undefined);
                  }, "Foto guardada.")
                }
              >
                <Check size={17} />
                Guardar foto
              </button>
              <button onClick={() => setFile(undefined)}>Cancelar</button>
            </>
          ) : remove ? (
            <>
              <button
                className="text-action"
                onClick={() =>
                  run(async () => {
                    await api("me/photo", undefined, "DELETE");
                    setUser({ ...user, photo: undefined });
                    ask(false);
                  }, "Foto eliminada.")
                }
              >
                Confirmar eliminación
              </button>
              <button onClick={() => ask(false)}>Cancelar</button>
            </>
          ) : (
            <>
              <button
                className="text-action"
                onClick={() => file.current?.click()}
              >
                <Camera size={17} />
                {user.photo ? "Cambiar foto" : "Subir foto"}
              </button>
              {user.photo && (
                <button onClick={() => ask(true)}>
                  <Trash2 size={16} />
                  Quitar
                </button>
              )}
            </>
          )}
        </div>
        {error && <p role="alert">{error}</p>}
      </div>
    </section>
  );
}

export function Profile({
  user,
  setUser,
  screen,
  onExpired,
  onSessions,
  onAdmin,
}: Props) {
  const [busy, setBusy] = useState(false);
  const [error, fail] = useState("");
  const [message, say] = useState("");
  const [contacts, setContacts] = useState<Contact[]>([]);
  useEffect(() => {
    let active = true;
    say("");
    fail("");
    if (["listas", "privacidad"].includes(screen) && user.role === "CLIENT")
      api<{ items: Contact[] }>("me/audience")
        .then((r) => {
          if (active) setContacts(r.items);
        })
        .catch(() => {
          if (active) fail("No se pudo cargar la lista de contactos.");
        });
    return () => {
      active = false;
    };
  }, [screen, user.role]);
  async function run(task: () => Promise<void>, success = "") {
    if (busy) return;
    setBusy(true);
    fail("");
    say("");
    try {
      await task();
      say(success);
    } catch (e) {
      if (e instanceof ApiError && e.status === 401) {
        onExpired("Inicia sesión de nuevo.");
        return;
      }
      fail(
        e instanceof ApiError
          ? e.message
          : "No se pudo completar la operación. Inténtalo de nuevo.",
      );
    } finally {
      setBusy(false);
    }
  }
  function details(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const body = Object.fromEntries(
      [...new FormData(event.currentTarget)].filter(([, v]) => v !== ""),
    );
    void run(
      async () => setUser(await api<User>("me", body, "PUT")),
      "Datos personales guardados.",
    );
  }
  return (
    <div className="profile">
      <header className="wrap">
        <Brand />
        <button
          disabled={busy}
          onClick={() =>
            run(async () => {
              await api("auth/logout", {});
              onExpired("Has cerrado sesión.");
            })
          }
        >
          <LogOut size={17} />
          Cerrar sesión
        </button>
      </header>
      <main className="profile-grid">
        <aside>
          <span className="eyebrow">Mi cuenta</span>
          <h3>{user.display_name}</h3>
          <p>@{user.username}</p>
          <nav aria-label="Mi cuenta">
            {user.role === "ADMIN" && (
              <a href="#admin">
                <ShieldCheck size={19} />
                Administración
              </a>
            )}
            {tabs
              .filter(
                ([hash]) =>
                  ![
                    "preferencias",
                    "contactos",
                    "listas",
                    "privacidad",
                    "suscripcion",
                  ].includes(hash) || user.role === "CLIENT",
              )
              .map(([hash, label, Icon]) => (
                <a
                  key={hash}
                  href={"#" + hash}
                  aria-current={screen === hash ? "page" : undefined}
                >
                  <Icon size={19} />
                  {label}
                </a>
              ))}
          </nav>
        </aside>
        <div className="editor">
          <h2>{tabs.find(([hash]) => hash === screen)?.[1]}</h2>
          <div className="feedback" aria-live="polite">
            {message && <p role="status">{message}</p>}
            {error && <p role="alert">{error}</p>}
          </div>
          <fieldset key={screen} disabled={busy}>
            {screen === "preferencias" && <Preferences onExpired={onExpired} />}
            {screen === "contactos" && (
              <Contacts user={user} onExpired={onExpired} />
            )}
            {screen === "listas" && (
              <Lists contacts={contacts} onExpired={onExpired} />
            )}
            {screen === "suscripcion" && <MyPlan onExpired={onExpired} />}
            {screen === "cuenta" && (
              <>
                <Photograph user={user} setUser={setUser} run={run} />
                <form className="pane" onSubmit={details}>
                  <h3>Datos personales</h3>
                  <div className="fields">
                    <label>
                      Nombre público
                      <input
                        required
                        name="display_name"
                        maxLength={80}
                        defaultValue={user.display_name}
                        autoComplete="name"
                      />
                    </label>
                    <label>
                      Nombre de usuario
                      <input
                        name="username"
                        maxLength={50}
                        defaultValue={user.username}
                        autoComplete="username"
                        required
                      />
                    </label>
                    <label>
                      Teléfono privado
                      <input
                        name="phone"
                        type="tel"
                        maxLength={25}
                        defaultValue={user.phone}
                        placeholder="+56 9 1234 5678"
                        autoComplete="tel"
                      />
                    </label>
                    <label>
                      Fecha de nacimiento
                      <input
                        name="birthday"
                        type="date"
                        max={new Date().toISOString().slice(0, 10)}
                        defaultValue={user.birthday}
                        autoComplete="bday"
                      />
                    </label>
                  </div>
                  <label>
                    Correo verificado
                    <input value={user.email} readOnly type="email" />
                    <small>
                      Solo tú puedes verlo. Se utiliza para iniciar sesión.
                    </small>
                  </label>
                  <button className="btn">Guardar cambios</button>
                </form>
              </>
            )}
            {screen === "privacidad" && (
              <>
                <p>
                  Tu nombre público y tu usuario identifican tu perfil. El
                  teléfono y el correo son privados.
                </p>
                {(["photo", "birthday"] as const).map((field) => (
                  <Audience
                    key={field}
                    field={field}
                    name={field === "photo" ? "Foto" : "Fecha de nacimiento"}
                    contacts={contacts}
                    initial={user[`${field}_access`]}
                    save={(value) =>
                      run(async () => {
                        await api(`me/${field}-access`, value, "PUT");
                        setUser({ ...user, [field + "_access"]: value });
                      }, "Privacidad guardada.")
                    }
                  />
                ))}
              </>
            )}
            {screen === "seguridad" && (
              <>
                <section className="pane">
                  <h3>Acceso a tu cuenta</h3>
                  <p>
                    {user.role === "ADMIN" ? "Administrador" : "Cliente"} ·
                    Doble factor{" "}
                    {user.totp_enabled ? "activado" : "desactivado"}
                  </p>
                  {user.role === "ADMIN" ? (
                    <button
                      className="row"
                      onClick={() =>
                        run(async () => {
                          await api("admin/session");
                          onAdmin();
                        })
                      }
                    >
                      Acceder como administrador
                      <ChevronRight size={18} />
                    </button>
                  ) : (
                    <a
                      className="row"
                      href={user.totp_enabled ? "#disable" : "#enable"}
                    >
                      {user.totp_enabled ? "Desactivar" : "Activar"} doble
                      factor
                      <ChevronRight size={18} />
                    </a>
                  )}
                  <button className="row" onClick={() => run(onSessions)}>
                    Ver sesiones abiertas
                    <ChevronRight size={18} />
                  </button>
                </section>
                <Password
                  change={(body) =>
                    run(async () => {
                      await api("me/password", body);
                      onExpired(
                        "Contraseña actualizada. Vuelve a iniciar sesión.",
                      );
                    })
                  }
                />
              </>
            )}
          </fieldset>
        </div>
      </main>
    </div>
  );
}
