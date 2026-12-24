import { useState, useEffect, type FormEvent } from "react";
import {
  Gift,
  Plus,
  ImagePlus,
  Check,
  ExternalLink,
  Trash2,
} from "lucide-react";
import { api, ApiError, type Access } from "./api";
import "./lists.css";

type List = { id: string; title: string; event_date?: string; access: Access };
type Wish = {
  id: string;
  title: string;
  link?: string;
  fulfilled: boolean;
  images: string[];
};
type Props = {
  contacts: { id: string; username: string }[];
  onExpired: (message: string) => void;
};
type Limits = {
  lists: number | null;
  wishes_per_list: number | null;
  images_per_wish: number;
  features: string[];
};
type Editor = { kind: "list"; value?: List } | { kind: "wish"; value?: Wish };
const modes = {
  PRIVATE: "Solo yo",
  CONTACTS: "Mis contactos",
  SELECTED_CONTACTS: "Contactos elegidos",
};
const removeMessage = "Esta acción no se puede deshacer.";
export function Lists({ contacts, onExpired }: Props) {
  const [lists, setLists] = useState<List[]>([]);
  const [current, select] = useState("");
  const [items, show] = useState<Wish[]>([]);
  const [limits, setLimits] = useState<Limits>();
  const [editor, edit] = useState<Editor>();
  const [selected, setSelected] = useState(false);
  const [busy, setBusy] = useState(true);
  const [error, fail] = useState("");
  const [notice, say] = useState("");
  const active = lists.find((l) => l.id === current);
  const history = current === "history";
  const full =
    limits?.wishes_per_list != null && items.length >= limits.wishes_per_list;
  const listFull = limits?.lists != null && lists.length >= limits.lists;

  async function load(id: string) {
    const [mine, sub] = await Promise.all([
      api<{ items: List[] }>("lists"),
      api<{ limits: Limits }>("me/subscription"),
    ]);
    const next =
      id === "history" || mine.items.some((l) => l.id === id)
        ? id
        : mine.items[0]?.id || "";
    const gifts = next
      ? await api<{ items: Wish[] }>(
          next === "history" ? "me/history" : "lists/" + next + "/wishes",
        )
      : { items: [] };
    setLists(mine.items);
    setLimits(sub.limits);
    select(next);
    show(gifts.items);
  }
  async function run(action: () => Promise<string>, message = "") {
    setBusy(true);
    fail("");
    say("");
    try {
      const id = await action();
      edit(undefined);
      await load(id);
      say(message);
    } catch (e) {
      if (e instanceof ApiError && e.status === 401) onExpired(e.message);
      else
        fail(
          e instanceof ApiError
            ? e.message
            : "No hay conexión con el servidor. Comprueba los cambios antes de volver a intentarlo.",
        );
    } finally {
      setBusy(false);
    }
  }
  useEffect(() => {
    void run(async () => "");
    // La carga inicial se realiza al montar la pestaña.
  }, []);
  function save(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (!editor) return;
    const form = new FormData(e.currentTarget);
    const title = String(form.get("title")).trim();
    const id = editor.value?.id;
    void run(async () => {
      if (editor.kind === "list") {
        const visibility = form.get("visibility");
        const recipients =
          visibility === "SELECTED_CONTACTS" ? form.getAll("recipients") : [];
        const event_date =
          form.get("date") ||
          (!limits?.features.includes("EVENTS")
            ? editor.value?.event_date
            : undefined);
        const result = await api<List>(
          id ? "lists/" + id : "lists",
          { title, event_date, access: { visibility, recipients } },
          id ? "PUT" : "POST",
        );
        return result.id;
      }
      await api(
        id ? "wishes/" + id : "lists/" + current + "/wishes",
        { title, link: form.get("link") || undefined },
        id ? "PUT" : "POST",
      );
      return current;
    }, "Cambios guardados.");
  }
  function remove(path: string, what: string) {
    if (window.confirm("¿Eliminar " + what + "? " + removeMessage))
      void run(async () => {
        await api(path, undefined, "DELETE");
        return current;
      }, "Se eliminó correctamente.");
  }
  function open(value: Editor) {
    edit(value);
    setSelected(
      value.kind === "list" &&
        value.value?.access.visibility === "SELECTED_CONTACTS",
    );
    fail("");
    say("");
  }
  const upgrade = (
    <a className="text-action" href="#suscripcion">
      Ver plan Premium
    </a>
  );
  return (
    <fieldset className="wishboard" disabled={busy}>
      {!limits && !busy && (
        <button onClick={() => void run(async () => "")}>Reintentar</button>
      )}
      {limits && (
        <>
          <div className="wishbar" hidden={!lists.length}>
            {lists.length > 0 && (
              <select
                aria-label="Lista activa"
                value={current}
                onChange={(e) => {
                  const id = e.target.value;
                  void run(async () => id);
                }}
              >
                {lists.map((l) => (
                  <option key={l.id} value={l.id}>
                    {l.title}
                  </option>
                ))}
                {limits.features.includes("HISTORY") && (
                  <option value="history">Historial de cumplidos</option>
                )}
              </select>
            )}
            {lists.length > 0 && !listFull && !editor && (
              <button
                className="text-action"
                onClick={() => open({ kind: "list" })}
              >
                <Plus size={17} />
                Nueva lista
              </button>
            )}
          </div>
          {editor ? (
            <form
              className="pane"
              key={editor.kind + (editor.value?.id || "")}
              onSubmit={save}
            >
              <h3>
                {editor.value ? "Editar" : "Crear"}{" "}
                {editor.kind === "list" ? "lista" : "deseo"}
              </h3>
              <label>
                Nombre {editor.kind === "list" ? "de la lista" : "del deseo"}
                <input
                  name="title"
                  required
                  maxLength={editor.kind === "list" ? 150 : 200}
                  defaultValue={editor.value?.title}
                  placeholder={
                    editor.kind === "list" ? "Mi cumpleaños" : "Auriculares"
                  }
                />
              </label>
              {editor.kind === "list" ? (
                <>
                  {limits.features.includes("EVENTS") && (
                    <label>
                      Fecha del evento (opcional)
                      <input
                        name="date"
                        type="date"
                        defaultValue={editor.value?.event_date}
                      />
                    </label>
                  )}
                  <label>
                    Quién puede ver esta lista
                    <select
                      name="visibility"
                      defaultValue={
                        editor.value?.access.visibility || "CONTACTS"
                      }
                      onChange={(e) =>
                        setSelected(e.target.value === "SELECTED_CONTACTS")
                      }
                    >
                      {Object.entries(modes).map(([v, label]) => (
                        <option key={v} value={v}>
                          {label}
                        </option>
                      ))}
                    </select>
                  </label>
                  <div className="audience" hidden={!selected}>
                    {!contacts.length && (
                      <p>Aún no tienes contactos aceptados.</p>
                    )}
                    {contacts.map((c) => (
                      <label key={c.id}>
                        <input
                          type="checkbox"
                          name="recipients"
                          value={c.id}
                          defaultChecked={editor.value?.access.recipients.includes(
                            c.id,
                          )}
                        />{" "}
                        @{c.username}
                      </label>
                    ))}
                  </div>
                </>
              ) : (
                <label>
                  Enlace HTTPS (opcional)
                  <input
                    type="url"
                    pattern="https://.+"
                    name="link"
                    maxLength={2048}
                    defaultValue={editor.value?.link}
                    placeholder="https://…"
                  />
                </label>
              )}
              <div className="tools">
                <button className="btn">
                  Guardar {editor.kind === "list" ? "lista" : "deseo"}
                </button>
                <button
                  type="button"
                  onClick={() => {
                    edit(undefined);
                    fail("");
                  }}
                >
                  Cancelar
                </button>
              </div>
            </form>
          ) : (
            <>
              {!active && !history && (
                <section className="pane welcome">
                  <Gift size={40} />
                  <h3>Tu primera lista</h3>
                  <p>
                    Guarda ideas de regalo con fotos y enlaces. Elige quién
                    puede verlas. Por defecto se comparten con tus contactos
                    aceptados.
                  </p>
                  <button
                    className="btn"
                    onClick={() => open({ kind: "list" })}
                  >
                    Crear mi primera lista
                  </button>
                </section>
              )}
              {active && (
                <section className="pane summary-list">
                  <span className="eyebrow">
                    {modes[active.access.visibility]}{" "}
                    {active.event_date &&
                      " · " + active.event_date.split("-").reverse().join("/")}
                  </span>
                  <h3>{active.title}</h3>
                  <p>
                    {items.length}
                    {limits.wishes_per_list !== null
                      ? " de " + limits.wishes_per_list
                      : ""}{" "}
                    deseos
                  </p>
                  <div className="tools">
                    <button
                      onClick={() => open({ kind: "list", value: active })}
                    >
                      Editar lista
                    </button>
                    <button
                      onClick={() =>
                        remove(
                          "lists/" + current,
                          "la lista y todos sus deseos",
                        )
                      }
                    >
                      Eliminar lista
                    </button>
                  </div>
                  {full ? (
                    <p role="status">
                      Alcanzaste el límite de deseos. {upgrade}
                    </p>
                  ) : (
                    <button
                      className="btn"
                      onClick={() => open({ kind: "wish" })}
                    >
                      <Plus size={18} />
                      Añadir deseo
                    </button>
                  )}
                  {listFull && !full && (
                    <small>
                      Para crear más listas, consulta tu{" "}
                      <a className="text-action" href="#suscripcion">
                        plan
                      </a>
                      .
                    </small>
                  )}
                </section>
              )}
              {history && !items.length && (
                <p>Aquí aparecerán tus deseos cumplidos.</p>
              )}
              {items.map((w) => (
                <article key={w.id} className="pane wish">
                  <div className="wishbar">
                    <h3>{w.title}</h3>
                    {w.fulfilled && <span>✓ Cumplido</span>}
                  </div>
                  {w.link && (
                    <a
                      href={w.link}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-action"
                    >
                      Ver enlace <ExternalLink size={14} />
                    </a>
                  )}
                  <div className="gallery">
                    {w.images.map((i) => (
                      <div key={i}>
                        <a
                          href={"/api/v1/images/" + i}
                          target="_blank"
                          rel="noreferrer"
                        >
                          <img src={"/api/v1/images/" + i} alt={w.title} />
                        </a>
                        {!history && (
                          <button
                            aria-label="Eliminar imagen"
                            onClick={() => remove("images/" + i, "la imagen")}
                          >
                            <Trash2 size={16} />
                          </button>
                        )}
                      </div>
                    ))}
                    {!history && w.images.length < limits.images_per_wish && (
                      <label>
                        <ImagePlus size={22} />
                        Añadir foto
                        <input
                          type="file"
                          accept="image/jpeg,image/png,image/webp"
                          onChange={(e) => {
                            const file = e.target.files?.[0];
                            e.target.value = "";
                            if (file)
                              void run(async () => {
                                const data = new FormData();
                                data.append("file", file);
                                await api("wishes/" + w.id + "/images", data);
                                return current;
                              }, "Imagen guardada.");
                          }}
                        />
                      </label>
                    )}
                  </div>
                  {!history && (
                    <div className="tools">
                      <button onClick={() => open({ kind: "wish", value: w })}>
                        Editar
                      </button>
                      <button
                        onClick={() =>
                          remove("wishes/" + w.id, "el deseo y sus fotos")
                        }
                      >
                        Eliminar
                      </button>
                      {!w.fulfilled && limits.features.includes("HISTORY") && (
                        <button
                          className="text-action"
                          onClick={() => {
                            if (
                              window.confirm(
                                "¿Marcar este deseo como cumplido? " +
                                  removeMessage,
                              )
                            )
                              void run(async () => {
                                await api(
                                  "wishes/" + w.id + "/fulfillment",
                                  {},
                                  "PUT",
                                );
                                return current;
                              }, "Deseo cumplido.");
                          }}
                        >
                          <Check size={16} />
                          Marcar cumplido
                        </button>
                      )}
                    </div>
                  )}
                </article>
              ))}
            </>
          )}
        </>
      )}
      {busy && <p role="status">Actualizando listas…</p>}
      {error && (
        <p role="alert">
          {error} {upgrade}
        </p>
      )}
      {notice && <p role="status">{notice}</p>}
    </fieldset>
  );
}
