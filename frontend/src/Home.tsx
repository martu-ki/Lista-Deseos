import { Catalog } from "./Plans";
import gift from "./regalo.svg";
import { ArrowRight, Gift, Heart, Link2, Palette, Stars } from "lucide-react";
export function Brand() {
  return (
    <a href="#inicio" className="logo">
      <span>
        <Gift size={22} />
      </span>
      Lista de Deseos
    </a>
  );
}
export function Home({ signed, admin }: { signed: boolean; admin: boolean }) {
  const destination = signed ? "#cuenta" : "#registro";
  return (
    <>
      <header className="wrap">
        <Brand />
        <nav>
          <a href="#como" className="optional">
            Cómo funciona
          </a>
          <a href="#planes" className="optional">
            Planes
          </a>
          {!signed && <a href="#login">Iniciar sesión</a>}
          <a className="btn small" href={destination}>
            {signed ? "Mi cuenta" : "Crear cuenta"}
          </a>
        </nav>
      </header>
      <main>
        <section className="hero wrap">
          <div className="copy">
            <span className="eyebrow">
              <Stars size={17} /> Regalos con intención
            </span>
            <h1>
              Que acierten con <em>tu regalo.</em>
            </h1>
            <p>
              Reúne tus ideas en una lista y comparte tus gustos con quienes más
              quieres.
            </p>
            <a className="btn" href={destination}>
              {signed ? "Ir a mi cuenta" : "Empezar gratis"}
              <ArrowRight size={19} />
            </a>
            <small>Sin tarjeta de crédito · Cuenta gratuita</small>
          </div>
          <img
            src={gift}
            alt="Un regalo con un gran lazo rojo, una estrella y una etiqueta de corazón"
          />
        </section>
        <section id="como">
          <div className="wrap">
            <h2>¿Cómo funciona?</h2>
            <div className="steps">
              {(
                [
                  [
                    Heart,
                    "Guarda tus deseos",
                    "Anota ese libro, esas zapatillas o una experiencia que te ilusiona.",
                  ],
                  [
                    Palette,
                    "Cuenta qué te gusta",
                    "Elige colores, tallas y estilos para orientar a quien te regala.",
                  ],
                  [
                    Link2,
                    "Comparte a tu manera",
                    "Conecta por QR o por nombre de usuario y elige quién ve cada lista.",
                  ],
                ] as const
              ).map(([Icon, title, text]) => (
                <article key={String(title)}>
                  <Icon />
                  <div>
                    <h3>{String(title)}</h3>
                    <p>{String(text)}</p>
                  </div>
                </article>
              ))}
            </div>
          </div>
        </section>
        <Catalog signed={signed} admin={admin} />
      </main>
      <footer>
        <Brand />
        <a href="#inicio">Volver arriba ↑</a>
      </footer>
    </>
  );
}
