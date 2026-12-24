import { lazy, Suspense, useEffect, useState } from "react";
import {
  Ban,
  Check,
  RefreshCw,
  Search,
  QrCode,
  ScanLine,
  UserPlus,
  UsersRound,
  ExternalLink,
} from "lucide-react";
import { api, ApiError, type User } from "./api";

import { SharedPreferences } from "./Preferences";
import "./contacts.css";

const MyCode = lazy(async () => ({
  default: (await import("./ContactQR")).MyCode,
}));
const Scan = lazy(async () => ({
  default: (await import("./ContactQR")).Scan,
}));
type Peer = Pick<User, "id" | "username" | "display_name">;
type Relation = {
  id: string;
  sender_id: string;
  peer: Peer;
  state: "PENDING" | "ACCEPTED" | "BLOCKED";
};
type List = { id: string; title: string };
type Gift = {
  id: string;
  title: string;
  link?: string;
  images: string[];
  fulfilled: boolean;
};
type Props = { user: Peer; onExpired: (message: string) => void };
type Group = "friends" | "received" | "sent" | "blocked";
const names = {
  friends: "Contactos",
  received: "Recibidas",
  sent: "Enviadas",
  blocked: "Bloqueados",
};
const empty = {
  friends:
    "Aún no tienes contactos. Busca a alguien por su @usuario o escanea su código.",
  received: "No tienes solicitudes pendientes.",
  sent: "No has enviado solicitudes pendientes.",
  blocked: "No tienes personas bloqueadas.",
};
const messages = {
  ACCEPT: "Solicitud aceptada.",
  CANCEL: "Solicitud retirada.",
  REJECT: "Solicitud rechazada.",
  REMOVE: "Contacto eliminado.",
  BLOCK: "Usuario bloqueado.",
  UNBLOCK:
    "Usuario desbloqueado. Para volver a compartir, hará falta una nueva solicitud.",
};
type Action = keyof typeof messages;
function Identity({ person }: { person: Peer }) {
  return (
    <div className="identity">
      <span aria-hidden="true">
        {person.display_name.slice(0, 1).toUpperCase()}
      </span>
      <div>
        <h3>{person.display_name}</h3>
        <p>@{person.username}</p>
      </div>
    </div>
  );
}
export function Contacts({ user, onExpired }: Props) {
  const [people, setPeople] = useState<Relation[]>([]);
  const [group, switchGroup] = useState<Group>("friends");
  const [mode, setMode] = useState<"search" | "qr" | "scan">("search");
  const [token, setToken] = useState("");
  const [match, setMatch] = useState<Peer>();
  const [busy, wait] = useState(true);
  const [quota, setQuota] = useState(false);
  const [error, fail] = useState("");
  const [notice, say] = useState("");
  const [viewer, showPreferences] = useState<string>();
  const [shared, setShared] = useState<{
    id: string;
    lists: List[];
    active?: string;
    gifts?: Gift[];
  }>();
  const [query, type] = useState("");
  const category = (r: Relation): Group =>
    r.state === "ACCEPTED"
      ? "friends"
      : r.state === "BLOCKED"
        ? "blocked"
        : r.sender_id === user.id
          ? "sent"
          : "received";
  const rows = people.filter((r) => category(r) === group);
  const existing = people.find((r) => r.peer.id === match?.id);
  async function run(fn: () => Promise<void>) {
    wait(true);
    setQuota(false);
    fail("");
    say("");
    try {
      await fn();
    } catch (e) {
      setQuota(e instanceof ApiError && e.code === "CONTACT_LIMIT_REACHED");
      if (e instanceof ApiError && e.status === 401) onExpired(e.message);
      else
        fail(
          e instanceof ApiError
            ? e.message
            : "No se pudo conectar. Actualiza tus contactos antes de volver a intentarlo.",
        );
    } finally {
      wait(false);
    }
  }
  async function reload() {
    showPreferences(undefined);
    setShared(undefined);
    setMatch(undefined);
    const result = await api<{ items: Relation[] }>("contacts");
    setPeople(result.items);
  }
  useEffect(() => {
    void run(reload);
  }, []);
  function discover(body: { username: string } | { qr_token: string }) {
    void run(async () => {
      setMatch(undefined);
      const result = await api<Peer>("contacts/resolve", body);
      setMatch(result);
      setMode("search");
      type("@" + result.username);
    });
  }
  function change(r: Relation, action: Action) {
    const who = "@" + r.peer.username;
    if (
      action === "REMOVE" &&
      !window.confirm(
        "¿Eliminar a " + who + "? Perderán el acceso compartido entre ustedes.",
      )
    )
      return;
    if (
      action === "BLOCK" &&
      !window.confirm(
        "¿Bloquear a " +
          who +
          "? Se eliminará el vínculo y no podrá enviarte solicitudes.",
      )
    )
      return;
    void run(async () => {
      await api("contacts/" + r.id, { action }, "PATCH");
      await reload();
      if (action === "ACCEPT") switchGroup("friends");
      say(messages[action]);
    });
  }
  function invite(person: Peer, block = false) {
    if (
      block &&
      !window.confirm(
        "¿Bloquear a @" + person.username + " e impedir sus solicitudes?",
      )
    )
      return;
    void run(async () => {
      await api(block ? "blocks" : "contacts", { user_id: person.id });
      await reload();
      type("");
      switchGroup(block ? "blocked" : "sent");
      say(block ? messages.BLOCK : "Solicitud enviada.");
    });
  }
  function view(person: Peer) {
    if (shared?.id === person.id) {
      showPreferences(undefined);
      setShared(undefined);
      return;
    }
    void run(async () => {
      showPreferences(undefined);
      setShared(undefined);
      const result = await api<{ items: List[] }>(
        "users/" + person.id + "/lists",
      );
      setShared({ id: person.id, lists: result.items });
    });
  }
  return (
    <fieldset className="contacts-panel" disabled={busy}>
      <section className="pane find-contact">
        <div className="contact-tabs">
          <button
            aria-pressed={mode === "search"}
            onClick={() => setMode("search")}
          >
            <Search size={17} />
            Buscar
          </button>
          <button
            aria-pressed={mode === "scan"}
            onClick={() => {
              setMatch(undefined);
              setMode("scan");
              fail("");
              say("");
            }}
          >
            <ScanLine size={17} />
            Escanear QR
          </button>
          <button
            aria-pressed={mode === "qr"}
            onClick={() =>
              void run(async () => {
                setMatch(undefined);
                setMode("qr");
                setToken((await api<{ qr_token: string }>("me/qr")).qr_token);
              })
            }
          >
            <QrCode size={17} />
            Mi QR
          </button>
        </div>
        <Suspense fallback={<p>Cargando QR…</p>}>
          {mode === "qr" && token && <MyCode token={token} />}
          {mode === "scan" && (
            <Scan resolve={(value) => discover({ qr_token: value })} />
          )}
        </Suspense>
        {mode === "search" && (
          <>
            <form
              onSubmit={(e) => {
                e.preventDefault();
                discover({ username: query.trim() });
              }}
            >
              <label>
                Nombre de usuario
                <input
                  required
                  maxLength={51}
                  placeholder="@nombre_usuario"
                  autoCapitalize="none"
                  value={query}
                  onChange={(e) => {
                    type(e.target.value);
                    setMatch(undefined);
                  }}
                />
              </label>
              <button className="btn" disabled={!query.trim()}>
                Buscar usuario
              </button>
            </form>
            {match && (
              <div className="contact-line">
                <Identity person={match} />
                <div className="tools">
                  <ReportButton
                    key={match.id}
                    peer={match}
                    onExpired={onExpired}
                  />
                  {existing ? (
                    <button
                      className="text-action"
                      onClick={() => {
                        switchGroup(category(existing));
                        setMatch(undefined);
                      }}
                    >
                      Ver en {names[category(existing)]}
                    </button>
                  ) : (
                    <>
                      <button
                        className="text-action"
                        onClick={() => invite(match)}
                      >
                        <UserPlus size={17} />
                        Enviar solicitud
                      </button>
                      <button onClick={() => invite(match, true)}>
                        <Ban size={16} />
                        Bloquear
                      </button>
                    </>
                  )}
                </div>
              </div>
            )}
          </>
        )}
      </section>
      {error && (
        <p role="alert">
          {error} {quota && <a href="#suscripcion">Mi plan</a>}
        </p>
      )}
      {notice && <p role="status">{notice}</p>}
      <section className="pane relations">
        <div className="people-head">
          <h3>
            <UsersRound size={21} />
            Mi red
          </h3>
          <button className="text-action" onClick={() => void run(reload)}>
            <RefreshCw size={16} />
            Actualizar
          </button>
        </div>
        <div className="contact-tabs">
          {(Object.keys(names) as Group[]).map((g) => (
            <button
              key={g}
              aria-pressed={group === g}
              onClick={() => {
                switchGroup(g);
                showPreferences(undefined);
                setShared(undefined);
                say("");
                fail("");
              }}
            >
              {names[g]}{" "}
              <span>{people.filter((r) => category(r) === g).length}</span>
            </button>
          ))}
        </div>
        {busy && <p role="status">Actualizando…</p>}
        {!busy && !rows.length && <p>{empty[group]}</p>}
        {rows.map((r) => (
          <article key={r.id}>
            <div className="contact-line">
              <Identity person={r.peer} />
              <div className="tools">
                {group === "friends" && (
                  <>
                    <button
                      className="text-action"
                      onClick={() => view(r.peer)}
                    >
                      {shared?.id === r.peer.id
                        ? "Cerrar listas"
                        : "Ver listas"}
                    </button>
                    <button
                      className="text-action"
                      aria-expanded={viewer === r.peer.id}
                      onClick={() => {
                        setShared(undefined);
                        showPreferences(
                          viewer === r.peer.id ? undefined : r.peer.id,
                        );
                      }}
                    >
                      {viewer === r.peer.id
                        ? "Cerrar preferencias"
                        : "Ver preferencias"}
                    </button>
                    <button onClick={() => change(r, "REMOVE")}>
                      Eliminar
                    </button>
                  </>
                )}
                {group === "received" && (
                  <>
                    <button
                      className="text-action"
                      onClick={() => change(r, "ACCEPT")}
                    >
                      <Check size={16} />
                      Aceptar
                    </button>
                    <button onClick={() => change(r, "REJECT")}>
                      Rechazar
                    </button>
                  </>
                )}
                {group === "sent" && (
                  <button onClick={() => change(r, "CANCEL")}>
                    Retirar solicitud
                  </button>
                )}
                <ReportButton peer={r.peer} onExpired={onExpired} />
                {group === "blocked" ? (
                  <button onClick={() => change(r, "UNBLOCK")}>
                    Desbloquear
                  </button>
                ) : (
                  <button onClick={() => change(r, "BLOCK")}>Bloquear</button>
                )}
              </div>
            </div>
            {group === "friends" && viewer === r.peer.id && (
              <SharedPreferences id={r.peer.id} onExpired={onExpired} />
            )}
            {shared?.id === r.peer.id && (
              <div className="shared-lists">
                {!shared.lists.length && (
                  <p>No hay listas compartidas contigo.</p>
                )}
                {shared.lists.map((list) => (
                  <button
                    key={list.id}
                    aria-pressed={list.id === shared.active}
                    onClick={() =>
                      void run(async () => {
                        setShared({ id: r.peer.id, lists: shared.lists });
                        const result = await api<{ items: Gift[] }>(
                          "lists/" + list.id + "/wishes",
                        );
                        setShared({
                          ...shared,
                          active: list.id,
                          gifts: result.items,
                        });
                      })
                    }
                  >
                    {list.title}
                  </button>
                ))}
                {shared.gifts?.length === 0 && (
                  <p>Esta lista todavía no tiene deseos.</p>
                )}
                {shared.gifts?.map((w) => (
                  <div key={w.id}>
                    <strong>
                      {w.title}
                      {w.fulfilled && " · Cumplido"}
                    </strong>
                    {w.link && (
                      <a
                        href={w.link}
                        target="_blank"
                        rel="noopener noreferrer"
                      >
                        Ver enlace <ExternalLink size={14} />
                      </a>
                    )}
                    {w.images.map((id) => (
                      <img
                        key={id}
                        loading="lazy"
                        src={"/api/v1/images/" + id}
                        alt={w.title}
                      />
                    ))}
                  </div>
                ))}
              </div>
            )}
          </article>
        ))}
      </section>
    </fieldset>
  );
}

function ReportButton({
  peer,
  onExpired,
}: {
  peer: Peer;
  onExpired: Props["onExpired"];
}) {
  const [open, show] = useState(false);
  const [sending, wait] = useState(false);
  const [error, fail] = useState("");
  const [sent, done] = useState(false);
  if (sent) return <small role="status">Reporte enviado.</small>;
  if (!open)
    return (
      <button type="button" onClick={() => show(true)}>
        Reportar
      </button>
    );
  return (
    <form
      className="report-form"
      onSubmit={async (e) => {
        e.preventDefault();
        const reason = String(
          new FormData(e.currentTarget).get("reason"),
        ).trim();
        if (!reason) {
          fail("Explica el motivo del reporte.");
          return;
        }
        wait(true);
        fail("");
        try {
          await api("reports", { user_id: peer.id, reason });
          done(true);
        } catch (e) {
          if (e instanceof ApiError && e.status === 401) onExpired(e.message);
          else
            fail(
              e instanceof ApiError
                ? e.message
                : "No se pudo enviar el reporte.",
            );
        } finally {
          wait(false);
        }
      }}
    >
      <label>
        Motivo del reporte de @{peer.username}
        <textarea
          name="reason"
          maxLength={500}
          required
          placeholder="Describe el incidente sin incluir datos sensibles."
        />
      </label>
      <small>
        El equipo de administración leerá el motivo. Reportar no bloquea a esta
        persona.
      </small>
      {error && <p role="alert">{error}</p>}
      <div className="tools">
        <button type="submit" disabled={sending} className="btn">
          Enviar reporte
        </button>
        <button
          type="button"
          disabled={sending}
          onClick={() => {
            show(false);
            fail("");
          }}
        >
          Cancelar
        </button>
      </div>
    </form>
  );
}
