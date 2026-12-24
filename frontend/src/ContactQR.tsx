import { useEffect, useRef, useState } from "react";
import { QRCodeCanvas } from "qrcode.react";
import { Camera, Download, ImagePlus } from "lucide-react";
import jsQR from "jsqr";

export function MyCode({ token }: { token: string }) {
  const ref = useRef<HTMLCanvasElement>(null);
  return (
    <div className="own-code">
      <QRCodeCanvas
        ref={ref}
        value={token}
        size={224}
        level="M"
        marginSize={4}
        title="Mi código de contacto"
      />
      <div>
        <h3>Mi código QR</h3>
        <p>
          Muéstralo para que puedan encontrarte. Tú decides si aceptas la
          solicitud.
        </p>
        <button
          type="button"
          className="text-action"
          onClick={() => {
            if (!ref.current) return;
            const link = document.createElement("a");
            link.href = ref.current.toDataURL("image/png");
            link.download = "mi-contacto.png";
            link.click();
          }}
        >
          <Download size={17} />
          Guardar QR
        </button>
      </div>
    </div>
  );
}
function recognized(value: string) {
  return /^LD1:[a-f0-9]{32}:[a-zA-Z0-9_-]{43}$/.test(value);
}
function decode(source: CanvasImageSource, width: number, height: number) {
  const scale = Math.min(1, 1200 / Math.max(width, height));
  const canvas = document.createElement("canvas");
  canvas.width = Math.round(width * scale);
  canvas.height = Math.round(height * scale);
  const ctx = canvas.getContext("2d", { willReadFrequently: true });
  if (!ctx || !canvas.width || !canvas.height) return;
  ctx.drawImage(source, 0, 0, canvas.width, canvas.height);
  const image = ctx.getImageData(0, 0, canvas.width, canvas.height);
  return jsQR(image.data, image.width, image.height)?.data;
}
export function Scan({ resolve }: { resolve: (value: string) => void }) {
  const [camera, setCamera] = useState(false);
  const [problem, setProblem] = useState("");
  const video = useRef<HTMLVideoElement>(null);
  const handler = useRef(resolve);
  useEffect(() => {
    handler.current = resolve;
  }, [resolve]);
  useEffect(() => {
    if (!camera) return;
    let stopped = false;
    let stream: MediaStream | undefined;
    let timer: number | undefined;
    const player = video.current;
    function stop() {
      stopped = true;
      window.clearTimeout(timer);
      stream?.getTracks().forEach((track) => track.stop());
      if (player && player.srcObject === stream) player.srcObject = null;
    }
    function frame() {
      if (stopped || !player) return;
      if (player.readyState >= 2) {
        const value = decode(player, player.videoWidth, player.videoHeight);
        if (value) {
          stop();
          setCamera(false);
          if (recognized(value)) handler.current(value);
          else setProblem("Este QR no es de Lista de Deseos.");
          return;
        }
      }
      timer = window.setTimeout(frame, 300);
    }
    async function start() {
      try {
        stream = await navigator.mediaDevices.getUserMedia({
          video: { facingMode: { ideal: "environment" } },
          audio: false,
        });
        if (stopped || !player) {
          stop();
          return;
        }
        player.srcObject = stream;
        await player.play();
        frame();
      } catch {
        if (!stopped) {
          setProblem(
            "No se pudo abrir la cámara. Revisa el permiso o elige una imagen.",
          );
          setCamera(false);
        }
        stop();
      }
    }
    void start();
    return stop;
  }, [camera]);
  return (
    <div className="reader">
      <p>
        Escanea el QR de Lista de Deseos o elige una captura. La imagen se
        procesa en tu dispositivo.
      </p>
      {camera && (
        <video
          ref={video}
          muted
          playsInline
          aria-label="Cámara para escanear QR"
        />
      )}
      <div className="tools">
        <button
          type="button"
          onClick={() => {
            setProblem("");
            setCamera(!camera);
          }}
        >
          <Camera size={18} />
          {camera ? "Cerrar cámara" : "Abrir cámara"}
        </button>
        <label className="qr-file">
          <ImagePlus size={18} />
          Elegir imagen
          <input
            type="file"
            accept="image/png,image/jpeg,image/webp"
            onChange={async (e) => {
              const file = e.target.files?.[0];
              e.target.value = "";
              if (!file) return;
              setCamera(false);
              setProblem("");
              if (file.size > 10 * 1024 * 1024) {
                setProblem("Usa una imagen de hasta 10 MB.");
                return;
              }
              try {
                const image = await createImageBitmap(file);
                try {
                  const value = decode(image, image.width, image.height);
                  if (value && recognized(value)) resolve(value);
                  else
                    setProblem(
                      "No se encontró un QR de Lista de Deseos legible.",
                    );
                } finally {
                  image.close();
                }
              } catch {
                setProblem("No se pudo leer la imagen. Prueba otra captura.");
              }
            }}
          />
        </label>
      </div>
      {problem && <p role="alert">{problem}</p>}
    </div>
  );
}
