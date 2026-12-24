import { useEffect, useRef, useState } from "react";
import {
  Palette,
  Ruler,
  Shirt,
  Sparkles,
  Plus,
  Trash2,
  LockKeyhole,
  UsersRound,
  Check,
} from "lucide-react";
import { api, ApiError, type Access } from "./api";
import "./preferences.css";

const categories = [
  ["COLOR", "Colores", "Color", "Azul marino", Palette],
  ["SIZE", "Tallas", "Talla", "Camiseta M", Ruler],
  ["TYPE", "Tipos de regalo", "Tipo de regalo", "Camiseta", Shirt],
  ["STYLE", "Estilos", "Estilo", "Casual", Sparkles],
] as const;
type Kind = (typeof categories)[number][0];
type Shared = { key: Kind; value: string };
type Entry = Shared & { access: Access };
type Row = Entry & { id: number };
type Contact = { id: string; username: string };
type Props = { onExpired: (message: string) => void };

function message(error: unknown) {
  return error instanceof ApiError
    ? error.message
    : "No se pudo conectar con el servidor. Vuelve a intentarlo.";
}
function blank(key: Kind, id: number): Row {
  return {
    id,
    key,
    value: "",
    access: {
      visibility: key === "SIZE" ? "PRIVATE" : "CONTACTS",
      recipients: [],
    },
  };
}
function payload(rows: Row[]): Entry[] {
  return rows
    .filter((row) => row.value.trim())
    .map(({ key, value, access }) => ({ key, value: value.trim(), access }));
}
function initial(entries: Entry[]): Row[] {
  let id = 0;
  return categories.flatMap(([key]) => {
    const values = entries.filter((e) => e.key === key);
    return values.length
      ? values.map((value) => ({ ...value, id: id++ }))
      : [blank(key, id++)];
  });
}

export function Preferences({ onExpired }: Props) {
  const [rows, setRows] = useState<Row[]>([]);
  const [saved, setSaved] = useState<Entry[]>([]);
  const [contacts, setContacts] = useState<Contact[]>([]);
  const [busy, setBusy] = useState(true);
  const [error, fail] = useState("");
  const [notice, say] = useState("");
  const sequence = useRef(0);
  const [attempt, retry] = useState(0);
  const expired = useRef(onExpired);
  useEffect(() => {
    expired.current = onExpired;
  }, [onExpired]);
  useEffect(() => {
    let active = true;
    setBusy(true);
    fail("");
    Promise.all([
      api<{ items: Entry[] }>("me/preferences"),
      api<{ items: Contact[] }>("me/audience"),
    ])
      .then(([prefs, people]) => {
        if (!active) return;
        const start = initial(prefs.items);
        setRows(start);
        setSaved(payload(start));
        sequence.current = start.length;
        setContacts(people.items);
      })
      .catch((e) => {
        if (!active) return;
        if (e instanceof ApiError && e.status === 401)
          expired.current(e.message);
        else fail(message(e));
      })
      .finally(() => {
        if (active) setBusy(false);
      });
    return () => {
      active = false;
    };
  }, [attempt]);

  const entries = payload(rows);
  const dirty = JSON.stringify(saved) !== JSON.stringify(entries);
  const invalid = entries.some(
    (e) =>
      e.access.visibility === "SELECTED_CONTACTS" &&
      !e.access.recipients.length,
  );
  function change(next: Row[]) {
    setRows(next);
    fail("");
    say("");
  }
  function update(row: Row, patch: Partial<Entry>) {
    change(rows.map((r) => (r.id === row.id ? { ...r, ...patch } : r)));
  }
  function reset(values: Entry[]) {
    const next = initial(values);
    sequence.current = next.length;
    change(next);
  }
  async function save() {
    if (!dirty || invalid || busy) return;
    if (
      saved.length > entries.length &&
      !window.confirm(
        "¿Guardar los cambios y eliminar las preferencias que quitaste?",
      )
    )
      return;
    setBusy(true);
    fail("");
    say("");
    try {
      await api("me/preferences", entries, "PUT");
      setSaved(entries);
      reset(entries);
      say("Preferencias guardadas.");
    } catch (e) {
      if (e instanceof ApiError && e.status === 401) onExpired(e.message);
      else fail(message(e));
    } finally {
      setBusy(false);
    }
  }
  if (!rows.length)
    return busy ? (
      <p role="status">Cargando preferencias…</p>
    ) : (
      <div>
        <p role="alert">{error}</p>
        <button onClick={() => retry(attempt + 1)}>Reintentar</button>
      </div>
    );
  return (
    <form
      className="preferences"
      onSubmit={(e) => {
        e.preventDefault();
        void save();
      }}
    >
      <p>
        Elige quién puede ver cada dato. Las tallas empiezan en «Solo yo». Deja
        en blanco lo que no quieras guardar.
      </p>
      <fieldset disabled={busy}>
        {categories.map(([key, title, label, example, Icon]) => {
          const group = rows.filter((r) => r.key === key);
          return (
            <section
              key={key}
              className="pane preference-section"
              aria-label={title}
            >
              <div className="pref-heading">
                <h3>
                  <Icon size={21} />
                  {title}
                </h3>
                <button
                  className="text-action"
                  type="button"
                  onClick={() =>
                    change([...rows, blank(key, sequence.current++)])
                  }
                >
                  <Plus size={16} />
                  Añadir {label.toLowerCase()}
                </button>
              </div>
              {group.map((row, i) => {
                const { visibility, recipients } = row.access;
                const audience = visibility === "SELECTED_CONTACTS";
                const name = label + " " + (i + 1);
                return (
                  <div className="pref-row" key={row.id}>
                    <label>
                      {name}
                      <input
                        type="text"
                        maxLength={200}
                        value={row.value}
                        placeholder={example}
                        onChange={(e) => update(row, { value: e.target.value })}
                      />
                    </label>
                    <label>
                      Visibilidad de {name.toLowerCase()}
                      <span className="pref-select">
                        {visibility === "PRIVATE" ? (
                          <LockKeyhole size={16} />
                        ) : (
                          <UsersRound size={16} />
                        )}
                        <select
                          value={visibility}
                          onChange={(e) =>
                            update(row, {
                              access: {
                                visibility: e.target
                                  .value as Access["visibility"],
                                recipients: [],
                              },
                            })
                          }
                        >
                          <option value="PRIVATE">Solo yo</option>
                          <option value="CONTACTS">Mis contactos</option>
                          <option value="SELECTED_CONTACTS">
                            Elegir contactos
                          </option>
                        </select>
                      </span>
                    </label>
                    <button
                      type="button"
                      aria-label={"Quitar " + name.toLowerCase()}
                      disabled={group.length === 1 && !row.value}
                      onClick={() =>
                        change(
                          group.length === 1
                            ? rows.map((r) =>
                                r.id === row.id ? blank(key, row.id) : r,
                              )
                            : rows.filter((r) => r.id !== row.id),
                        )
                      }
                    >
                      <Trash2 size={18} />
                    </button>
                    {audience && (
                      <div
                        className="contacts"
                        role="group"
                        aria-label={"Destinatarios de " + name.toLowerCase()}
                      >
                        {contacts.map((c) => (
                          <label key={c.id}>
                            <input
                              type="checkbox"
                              checked={recipients.includes(c.id)}
                              onChange={(e) =>
                                update(row, {
                                  access: {
                                    visibility,
                                    recipients: e.target.checked
                                      ? [...recipients, c.id]
                                      : recipients.filter((id) => id !== c.id),
                                  },
                                })
                              }
                            />
                            @{c.username}
                          </label>
                        ))}
                        {!recipients.length && (
                          <small>
                            {contacts.length
                              ? "Selecciona al menos un contacto."
                              : "Aún no tienes contactos aceptados. Puedes elegir «Solo yo»."}
                          </small>
                        )}
                      </div>
                    )}
                  </div>
                );
              })}
            </section>
          );
        })}
        <div className="pref-actions">
          <button type="submit" className="btn" disabled={!dirty || invalid}>
            <Check size={17} />
            {busy ? "Guardando…" : "Guardar preferencias"}
          </button>
          {dirty && (
            <button type="button" onClick={() => reset(saved)}>
              Descartar cambios
            </button>
          )}
          {invalid && <p role="alert">Revisa los destinatarios elegidos.</p>}
          {error && <p role="alert">{error}</p>}
          {notice && <p role="status">{notice}</p>}
        </div>
      </fieldset>
    </form>
  );
}

export function SharedPreferences({ id, onExpired }: Props & { id: string }) {
  const [items, setItems] = useState<Shared[]>();
  const [error, fail] = useState("");
  const expired = useRef(onExpired);
  useEffect(() => {
    expired.current = onExpired;
  }, [onExpired]);
  useEffect(() => {
    let active = true;
    setItems(undefined);
    fail("");
    api<{ items: Shared[] }>("users/" + id + "/preferences")
      .then((r) => {
        if (active) setItems(r.items);
      })
      .catch((e) => {
        if (!active) return;
        if (e instanceof ApiError && e.status === 401)
          expired.current(e.message);
        else fail(message(e));
      });
    return () => {
      active = false;
    };
  }, [id]);
  if (error) return <p role="alert">{error}</p>;
  if (!items) return <p role="status">Consultando preferencias…</p>;
  if (!items.length) return <p>No hay preferencias compartidas contigo.</p>;
  return (
    <dl className="shared-prefs">
      {categories.map(([key, title, , , Icon]) => {
        const group = items.filter((item) => item.key === key);
        return group.length ? (
          <div key={key}>
            <dt>
              <Icon size={16} />
              {title}
            </dt>
            {group.map((item, i) => (
              <dd key={i}>{item.value}</dd>
            ))}
          </div>
        ) : null;
      })}
    </dl>
  );
}
