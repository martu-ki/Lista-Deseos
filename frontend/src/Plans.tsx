import { useEffect, useState } from "react";
import { ArrowRight, Check, Crown, RefreshCw } from "lucide-react";
import { api, ApiError } from "./api";
import "./plans.css";

type Interval = "MONTH" | "YEAR";
type Limits = {
  lists: number | null;
  contacts: number | null;
  wishes_per_list: number | null;
  images_per_wish: number;
};
type Plan = Limits & {
  name: "FREE" | "PREMIUM";
  monthly_clp: number;
  annual_clp: number;
  features: string[];
};
type Order = { id: string; interval: Interval; amount_clp: number };
type Subscription = {
  plan: Plan["name"];
  state: keyof typeof states;
  covered_until?: string;
  interval?: Interval;
  pending?: Order;
  usage: Record<keyof Limits, number>;
  limits: Plan;
};
const states = {
  FREE: "Sin costo",
  ACTIVE: "Activa",
  PENDING_PAYMENT: "Pago pendiente",
  CANCELLED: "Renovación cancelada",
  PAST_DUE: "Pago atrasado",
  EXPIRED: "Cobertura vencida",
};
const metrics = [
  ["lists", "Listas"],
  ["contacts", "Contactos"],
  ["wishes_per_list", "Deseos por lista"],
  ["images_per_wish", "Imágenes por deseo"],
] as const;
const money = (value: number) => "$" + value.toLocaleString("es-CL");
const period = (value: Interval) => (value === "YEAR" ? "año" : "mes");
const price = (plan: Plan, interval: Interval) =>
  interval === "YEAR" ? plan.annual_clp : plan.monthly_clp;
const date = (value: string) =>
  new Date(value).toLocaleString("es-CL", {
    dateStyle: "long",
    timeStyle: "short",
  });

function Period({
  value,
  change,
}: {
  value: Interval;
  change: (v: Interval) => void;
}) {
  return (
    <div className="period" role="group" aria-label="Período de suscripción">
      {(["MONTH", "YEAR"] as const).map((x) => (
        <button
          key={x}
          type="button"
          aria-pressed={x === value}
          onClick={() => change(x)}
        >
          {x === "MONTH" ? "Mensual" : "Anual"}
        </button>
      ))}
    </div>
  );
}

function benefits(plan: Plan) {
  const {
    lists,
    contacts,
    wishes_per_list: wishes,
    images_per_wish: images,
    features,
  } = plan;
  return [
    lists === null
      ? "Listas ilimitadas"
      : lists === 1
        ? "1 lista"
        : lists + " listas",
    wishes === null
      ? "Deseos ilimitados por lista"
      : wishes + " deseos por lista",
    contacts === null ? "Contactos ilimitados" : contacts + " contactos",
    images === 1 ? "1 imagen por deseo" : images + " imágenes por deseo",
    ...(features.includes("EVENTS")
      ? ["Listas por evento y personalización"]
      : []),
    ...(features.includes("HISTORY")
      ? ["Historial y recordatorios de cumpleaños"]
      : []),
  ];
}

function usePlans() {
  const [items, setItems] = useState<Plan[]>([]);
  const [error, fail] = useState(false);
  const [attempt, retry] = useState(0);
  useEffect(() => {
    let current = true;
    fail(false);
    api<{ items: Plan[] }>("plans")
      .then((data) => {
        if (
          !data.items?.some((p) => p.name === "FREE") ||
          !data.items?.some((p) => p.name === "PREMIUM")
        )
          throw new Error();
        if (current) setItems(data.items);
      })
      .catch(() => {
        if (current) fail(true);
      });
    return () => {
      current = false;
    };
  }, [attempt]);
  return {
    items,
    feedback: error ? (
      <p role="alert">
        No se pudo cargar el catálogo.{" "}
        <button className="text-action" onClick={() => retry(attempt + 1)}>
          Reintentar
        </button>
      </p>
    ) : !items.length ? (
      <p role="status">Cargando planes…</p>
    ) : null,
  };
}

export function Catalog({
  signed,
  admin,
}: {
  signed: boolean;
  admin: boolean;
}) {
  const [interval, choose] = useState<Interval>("MONTH");
  const { items, feedback } = usePlans();
  return (
    <section id="planes" className="wrap">
      <h2>Elige tu plan</h2>
      <p>
        Ambos incluyen perfil, preferencias, enlaces, búsqueda, QR y doble
        factor. Las listas y los contactos se habilitarán por etapas.
      </p>
      {feedback}
      {!!items.length && (
        <>
          <Period value={interval} change={choose} />
          <div className="plans">
            {items.map((plan) => {
              const premium = plan.name === "PREMIUM";
              const saving = plan.monthly_clp * 12 - plan.annual_clp;
              return (
                <article key={plan.name}>
                  <b>{premium ? "Premium" : "Gratis"}</b>
                  <h3>
                    {money(price(plan, interval))}{" "}
                    <small>CLP / {period(interval)}</small>
                  </h3>
                  <p>
                    {!premium
                      ? "Sin tarjeta de crédito"
                      : interval === "YEAR"
                        ? "Ahorras " + money(saving) + " CLP al año"
                        : "O " + money(plan.annual_clp) + " CLP al año"}
                  </p>
                  <ul>
                    {benefits(plan).map((t) => (
                      <li key={t}>
                        <Check size={17} />
                        {t}
                      </li>
                    ))}
                  </ul>
                  {!admin && (
                    <a
                      className="btn"
                      href={signed ? "#suscripcion" : "#registro"}
                    >
                      {signed
                        ? "Ver mi plan"
                        : premium
                          ? "Registrarme y ver Premium"
                          : "Crear cuenta gratis"}
                      <ArrowRight size={17} />
                    </a>
                  )}
                </article>
              );
            })}
          </div>
          <small className="catalog-note">
            Todas las cuentas empiezan en GRATIS. Las solicitudes PREMIUM son de
            prueba y no generan cargos.
          </small>
        </>
      )}
    </section>
  );
}

function Consumption({ data }: { data: Subscription }) {
  return (
    <section className="pane">
      <h3>Uso de tu plan</h3>
      <p>
        Para deseos e imágenes se muestra el mayor uso en una sola lista o
        deseo.
      </p>
      <div className="metrics">
        {metrics.map(([key, name]) => {
          const used = data.usage[key],
            limit = data.limits[key];
          return (
            <div key={key}>
              <div className="meter-label">
                <span>{name}</span>
                <strong>
                  {used} / {limit ?? "Sin límite"}
                </strong>
              </div>
              {limit !== null && (
                <progress
                  max={limit}
                  value={Math.min(used, limit)}
                  aria-label={name}
                />
              )}
              {limit !== null && used >= limit && (
                <small>
                  {used === limit
                    ? "Límite alcanzado"
                    : "Conservas tus datos. No puedes añadir más donde superas el límite."}
                </small>
              )}
            </div>
          );
        })}
      </div>
    </section>
  );
}

export function MyPlan({
  onExpired,
}: {
  onExpired: (message: string) => void;
}) {
  const { items, feedback } = usePlans();
  const [data, setData] = useState<Subscription>();
  const [interval, choose] = useState<Interval>("MONTH");
  const [confirm, setConfirm] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, fail] = useState("");
  const [attempt, retry] = useState(0);
  const premium = items.find((p) => p.name === "PREMIUM");
  useEffect(() => {
    let current = true;
    setBusy(true);
    fail("");
    setConfirm(false);
    api<Subscription>("me/subscription")
      .then((s) => {
        if (current) setData(s);
      })
      .catch((e) => {
        if (!current) return;
        if (e.status === 401) onExpired("Vuelve a iniciar sesión.");
        else fail("No se pudo consultar tu suscripción.");
      })
      .finally(() => {
        if (current) setBusy(false);
      });
    return () => {
      current = false;
    };
  }, [attempt]);
  async function change(action: "request" | "cancel") {
    setBusy(true);
    fail("");
    try {
      if (action === "request") {
        await api("checkouts", { interval }, "POST", crypto.randomUUID());
        setData(await api<Subscription>("me/subscription"));
      } else setData(await api<Subscription>("me/subscription/cancel", {}));
      setConfirm(false);
    } catch (e) {
      if (e instanceof ApiError && e.status === 401)
        onExpired("Vuelve a iniciar sesión.");
      else
        fail(
          e instanceof ApiError
            ? e.message
            : "No se pudo comprobar el resultado. Actualiza el estado antes de reintentar.",
        );
    } finally {
      setBusy(false);
    }
  }
  const pending = data?.pending;
  const canCancel =
    pending || data?.state === "ACTIVE" || data?.state === "PAST_DUE";
  return (
    <fieldset className="subscription" disabled={busy}>
      {error && <p role="alert">{error}</p>}
      {!data && busy && <p role="status">Consultando tu plan…</p>}
      <section className="pane summary">
        <div className="plan-line">
          <span className="eyebrow">
            <Crown size={18} />
            Plan actual
          </span>
          <button className="text-action" onClick={() => retry(attempt + 1)}>
            <RefreshCw size={15} />
            Actualizar
          </button>
        </div>
        {data && (
          <>
            <h3>{data.plan === "FREE" ? "Gratis" : "Premium"}</h3>
            <p role="status">{states[data.state]}</p>
            {data.covered_until && data.plan === "PREMIUM" && (
              <p>
                Tu cobertura {data.interval === "YEAR" ? "anual" : "mensual"} se
                mantiene hasta el {date(data.covered_until)}.
              </p>
            )}
            {data.state === "EXPIRED" && (
              <p>
                Conservas tus datos. Los límites de GRATIS se aplican a las
                nuevas incorporaciones.
              </p>
            )}
            {pending && (
              <div className="order">
                <strong>
                  Solicitud PREMIUM · {money(pending.amount_clp)} CLP /{" "}
                  {period(pending.interval)}
                </strong>
                <p>
                  Esperando confirmación de prueba. La solicitud no genera
                  cargos ni cambia tu plan por sí sola.
                </p>
                <small>Referencia de la solicitud</small>
                <code>{pending.id}</code>
              </div>
            )}
            {canCancel &&
              (confirm ? (
                <div className="order">
                  <p>
                    {pending
                      ? "¿Quieres anular esta solicitud sin modificar tu cobertura?"
                      : "¿Cancelar la renovación? Mantendrás PREMIUM hasta terminar el período cubierto."}
                  </p>
                  <div className="tools">
                    <button
                      className="text-action"
                      onClick={() => change("cancel")}
                    >
                      Confirmar cancelación
                    </button>
                    <button onClick={() => setConfirm(false)}>Volver</button>
                  </div>
                </div>
              ) : (
                <button
                  className="text-action cancel"
                  onClick={() => setConfirm(true)}
                >
                  {pending ? "Anular solicitud" : "Cancelar renovación"}
                </button>
              ))}
          </>
        )}
      </section>
      {data && <Consumption data={data} />}
      {data &&
        !pending &&
        data.state !== "ACTIVE" &&
        (feedback ??
          (premium && (
            <section className="pane upgrade">
              <h3>
                {data.plan === "FREE" ? "Pasar a Premium" : "Renovar Premium"}
              </h3>
              <p>Elige el período que quieres solicitar.</p>
              <Period value={interval} change={choose} />
              <strong>
                {money(price(premium, interval))} CLP / {period(interval)}
              </strong>
              <ul>
                {benefits(premium).map((t) => (
                  <li key={t}>
                    <Check size={16} />
                    {t}
                  </li>
                ))}
              </ul>
              <p>
                Entorno de prueba sin cobro. La activación requiere confirmación
                interna. Algunas funciones se incorporarán en próximas fases.
              </p>
              <button className="btn" onClick={() => change("request")}>
                Solicitar Premium {interval === "YEAR" ? "anual" : "mensual"}
              </button>
            </section>
          )))}
      <a className="text-action" href="#planes">
        Comparar planes <ArrowRight size={16} />
      </a>
    </fieldset>
  );
}
