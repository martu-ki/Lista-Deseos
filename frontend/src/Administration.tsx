import { useState, useEffect } from "react";
import {
  LayoutDashboard,
  UsersRound,
  Crown,
  Flag,
  ScrollText,
  RefreshCw,
  LogOut,
  ChevronRight,
  ShieldCheck,
  Search,
} from "lucide-react";
import { api, ApiError } from "./api";
import { Brand } from "./Home";
import "./administration.css";

const nav = [
  ["stats", "Resumen", LayoutDashboard],
  ["users", "Usuarios", UsersRound],
  ["subscriptions", "Suscripciones", Crown],
  ["reports", "Reportes", Flag],
  ["audit", "Auditoría", ScrollText],
] as const;
type View = (typeof nav)[number][0];
type Stats = {
  users: number;
  active_subscriptions: number;
  open_reports: number;
};
type Person = {
  id: string;
  username: string;
  state: "ACTIVE" | "PENDING" | "SUSPENDED";
};
type Report = {
  id: string;
  user_id: string;
  status: "OPEN" | "REVIEWING" | "CLOSED";
  reason: string;
};
type Audit = {
  id: string;
  action: string;
  actor_id?: string;
  target: string;
  reason?: string;
  created_at: string;
};
type Plan = {
  plan: "FREE" | "PREMIUM";
  state: string;
  interval?: string;
  covered_until?: string;
};
type Page<T> = { items: T[]; next_cursor: string | null };
type Result = Stats | Page<Person> | Page<Report> | Page<Audit>;
const labels: Record<string, string> = {
  ACTIVE: "Activa",
  PENDING: "Pendiente de verificación",
  SUSPENDED: "Suspendida",
  OPEN: "Abierto",
  REVIEWING: "En revisión",
  CLOSED: "Cerrado",
  FREE: "Gratis",
  PREMIUM: "Premium",
  PAST_DUE: "Pago atrasado",
  CANCELLED: "Cancelada",
  EXPIRED: "Vencida",
  PENDING_PAYMENT: "Pago pendiente",
  SUSPEND: "Suspensión",
  REACTIVATE: "Reactivación",
  ACCESS_DENIED: "Acceso denegado",
  REPORT_REVIEWING: "Reporte en revisión",
  REPORT_CLOSED: "Reporte cerrado",
  ADMIN_CREATED: "Alta administrativa interna",
};
type Query = { view: View; q?: string; state?: string; cursor?: string };
type Props = { onExit: (message: string) => void };
export function Administration({ onExit }: Props) {
  const [query, setQuery] = useState<Query>({ view: "stats" });
  const { view } = query;
  const [data, setData] = useState<Result>();
  const [busy, setBusy] = useState(true);
  const [error, fail] = useState("");
  const [notice, say] = useState("");
  const [target, choose] = useState<Person>();
  const [why, reason] = useState("");
  const [plan, showPlan] = useState<Plan>();
  const [verified, verify] = useState(false);
  function reset() {
    choose(undefined);
    reason("");
    showPlan(undefined);
  }
  async function run(task: () => Promise<void>) {
    setBusy(true);
    fail("");
    say("");
    try {
      await task();
    } catch (e) {
      if (e instanceof ApiError && [401, 403].includes(e.status)) {
        setData(undefined);
        verify(false);
        onExit(e.message);
      } else
        fail(
          e instanceof ApiError
            ? e.message
            : "No se pudo conectar. Actualiza el panel para comprobar el estado.",
        );
    } finally {
      setBusy(false);
    }
  }
  async function load(next: Query) {
    reset();
    setData(undefined);
    setQuery(next);
    const params = new URLSearchParams();
    if (next.q) params.set("q", next.q);
    if (next.state) params.set("state", next.state);
    if (next.cursor) params.set("cursor", next.cursor);
    const endpoint = next.view === "subscriptions" ? "users" : next.view;
    setData(
      await api<Result>(
        "admin/" + endpoint + (params.size ? "?" + params : ""),
      ),
    );
  }
  function go(next: Query) {
    void run(async () => {
      if (!verified) {
        await api("admin/session");
        verify(true);
      }
      await load(next);
    });
  }
  useEffect(() => {
    go({ view: "stats" });
  }, []);
  const directory = view === "users" || view === "subscriptions";
  const cursor = data && "next_cursor" in data ? data.next_cursor : null;
  function statusChange(person: Person) {
    const restore = person.state === "SUSPENDED";
    void run(async () => {
      await api(
        "admin/users/" + person.id + (restore ? "/reactivate" : "/suspend"),
        restore ? {} : { reason: why.trim() },
      );
      await load({ ...query, cursor: undefined });
      say(
        restore
          ? "Cuenta reactivada. Debe iniciar sesión de nuevo."
          : "Cuenta suspendida. Se revocaron las sesiones y los desafíos de acceso.",
      );
    });
  }
  function resolve(item: Report, status: "REVIEWING" | "CLOSED") {
    if (
      status === "CLOSED" &&
      !window.confirm("¿Cerrar este reporte? No se podrá reabrir.")
    )
      return;
    void run(async () => {
      await api("admin/reports/" + item.id, { status }, "PATCH");
      await load(query);
      say(status === "CLOSED" ? "Reporte cerrado." : "Reporte en revisión.");
    });
  }
  return (
    <div className="profile administration">
      <header className="wrap">
        <Brand />
        <a href="#cuenta">Mi cuenta</a>
        <button
          disabled={busy}
          onClick={() =>
            void run(async () => {
              await api("auth/logout", {});
              onExit("Has cerrado sesión.");
            })
          }
        >
          <LogOut size={17} />
          Cerrar sesión
        </button>
      </header>
      <main className="profile-grid">
        <aside>
          <span className="eyebrow">Administración</span>
          <nav aria-label="Administración">
            {nav.map(([id, title, Icon]) => (
              <button
                key={id}
                disabled={busy || !verified}
                aria-current={id === view ? "page" : undefined}
                onClick={() => go({ view: id })}
              >
                <Icon size={18} />
                {title}
              </button>
            ))}
          </nav>
        </aside>
        <div className="editor">
          <div className="admin-heading">
            <h2>{nav.find(([id]) => id === view)?.[1]}</h2>
            <button
              className="text-action"
              disabled={busy}
              onClick={() => go(query)}
            >
              <RefreshCw size={16} />
              Actualizar
            </button>
          </div>
          {verified && (
            <p className="verification">
              <ShieldCheck size={16} />
              Sesión administrativa con doble factor
            </p>
          )}
          {error && <p role="alert">{error}</p>}
          {notice && <p role="status">{notice}</p>}
          {busy && <p role="status">Consultando el servidor…</p>}
          <fieldset disabled={busy}>
            {data && "users" in data && (
              <div className="metrics">
                {(
                  [
                    ["users", "Cuentas de cliente", data.users, UsersRound],
                    [
                      "subscriptions",
                      "Premium con cobertura",
                      data.active_subscriptions,
                      Crown,
                    ],
                    ["reports", "Reportes sin cerrar", data.open_reports, Flag],
                  ] as const
                ).map(([id, title, n, Icon]) => (
                  <button
                    key={id}
                    className="pane"
                    onClick={() => go({ view: id })}
                  >
                    <Icon size={23} />
                    <strong>{n}</strong>
                    {title}
                    <ChevronRight size={16} />
                  </button>
                ))}
              </div>
            )}
            {directory && verified && (
              <form
                key={JSON.stringify(query)}
                className="filters"
                onSubmit={(e) => {
                  e.preventDefault();
                  const f = new FormData(e.currentTarget);
                  go({
                    view,
                    q: String(f.get("q")).trim(),
                    state: String(f.get("state")),
                  });
                }}
              >
                <label>
                  Usuario o ID
                  <input
                    type="search"
                    name="q"
                    placeholder="@usuario"
                    defaultValue={query.q}
                    maxLength={50}
                  />
                </label>
                <label>
                  Estado de cuenta
                  <select name="state" defaultValue={query.state}>
                    <option value="">Todos</option>
                    <option value="ACTIVE">Activa</option>
                    <option value="PENDING">Pendiente</option>
                    <option value="SUSPENDED">Suspendida</option>
                  </select>
                </label>
                <button className="btn">
                  <Search size={15} />
                  Buscar
                </button>
              </form>
            )}
            {data && "items" in data && (
              <>
                {!data.items.length && (
                  <p>No hay resultados para esta consulta.</p>
                )}
                {directory &&
                  (data as Page<Person>).items.map((p) => (
                    <article key={p.id} className="pane">
                      <div className="admin-heading">
                        <h3>@{p.username}</h3>
                        <span className={"tag " + p.state}>
                          {labels[p.state]}
                        </span>
                      </div>
                      <small>ID · {p.id}</small>
                      <div className="tools">
                        {view === "users" ? (
                          <button
                            className="text-action"
                            onClick={() => {
                              reset();
                              choose(p);
                            }}
                          >
                            {p.state === "SUSPENDED"
                              ? "Reactivar"
                              : "Suspender"}
                          </button>
                        ) : (
                          <button
                            className="text-action"
                            onClick={() =>
                              void run(async () => {
                                reset();
                                const result = await api<Plan>(
                                  "admin/users/" + p.id + "/subscription",
                                );
                                choose(p);
                                showPlan(result);
                              })
                            }
                          >
                            Ver suscripción
                          </button>
                        )}
                      </div>
                      {target?.id === p.id && view === "users" && (
                        <form
                          className="decision"
                          onSubmit={(e) => {
                            e.preventDefault();
                            statusChange(p);
                          }}
                        >
                          {p.state === "SUSPENDED" ? (
                            <p>
                              La cuenta podrá volver a iniciar sesión si ya
                              verificó su correo. Las sesiones anteriores
                              seguirán cerradas.
                            </p>
                          ) : (
                            <>
                              <p>
                                Se cerrarán todas las sesiones de @{p.username}.
                                El motivo quedará en la auditoría.
                              </p>
                              <label>
                                Motivo de suspensión
                                <textarea
                                  value={why}
                                  required
                                  maxLength={500}
                                  onChange={(e) => reason(e.target.value)}
                                  placeholder="Describe el motivo sin incluir datos sensibles"
                                />
                              </label>
                            </>
                          )}
                          <div className="tools">
                            <button
                              className="btn"
                              disabled={p.state !== "SUSPENDED" && !why.trim()}
                            >
                              {p.state === "SUSPENDED"
                                ? "Confirmar reactivación"
                                : "Confirmar suspensión"}
                            </button>
                            <button type="button" onClick={reset}>
                              Cancelar
                            </button>
                          </div>
                        </form>
                      )}
                      {target?.id === p.id && plan && (
                        <div className="decision">
                          <strong>
                            {labels[plan.plan]} · {labels[plan.state]}
                          </strong>
                          {plan.interval && (
                            <p>
                              {plan.interval === "MONTH" ? "Mensual" : "Anual"}
                            </p>
                          )}
                          {plan.covered_until && (
                            <p>
                              Cobertura hasta{" "}
                              {new Date(plan.covered_until).toLocaleString()}
                            </p>
                          )}
                        </div>
                      )}
                    </article>
                  ))}
                {view === "reports" &&
                  (data as Page<Report>).items.map((r) => (
                    <article key={r.id} className="pane">
                      <div className="admin-heading">
                        <h3>Reporte</h3>
                        <span className="tag">{labels[r.status]}</span>
                      </div>
                      <small>ID · {r.id}</small>
                      <p>{r.reason}</p>
                      <div className="tools">
                        <button
                          className="text-action"
                          onClick={() => go({ view: "users", q: r.user_id })}
                        >
                          Ver cuenta reportada
                        </button>
                        {r.status === "OPEN" && (
                          <button onClick={() => resolve(r, "REVIEWING")}>
                            Revisar
                          </button>
                        )}
                        {r.status !== "CLOSED" && (
                          <button onClick={() => resolve(r, "CLOSED")}>
                            Cerrar reporte
                          </button>
                        )}
                      </div>
                    </article>
                  ))}
                {view === "audit" &&
                  (data as Page<Audit>).items.map((row) => (
                    <article key={row.id} className="pane">
                      <div className="admin-heading">
                        <h3>{labels[row.action] || row.action}</h3>
                        <time dateTime={row.created_at}>
                          {new Date(row.created_at).toLocaleString()}
                        </time>
                      </div>
                      <p>
                        Actor ·{" "}
                        {row.actor_id ||
                          (row.action === "ADMIN_CREATED"
                            ? "Comando interno"
                            : "Sin sesión")}
                      </p>
                      <p>Recurso · {row.target}</p>
                      {row.reason && <p>Motivo · {row.reason}</p>}
                    </article>
                  ))}
                <div className="tools">
                  {query.cursor && (
                    <button onClick={() => go({ ...query, cursor: undefined })}>
                      Primera página
                    </button>
                  )}
                  {cursor && (
                    <button onClick={() => go({ ...query, cursor })}>
                      Siguiente página <ChevronRight size={16} />
                    </button>
                  )}
                </div>
              </>
            )}
          </fieldset>
        </div>
      </main>
    </div>
  );
}
