import { useEffect, useRef, useState } from "react";
import * as $3Dmol from "3dmol";

export type Representation = "cartoon" | "surface" | "spheres";

export interface ResidueStyle { color: string; analysed: boolean }

interface Props {
  pdb: string;
  colors: Map<number, ResidueStyle>;
  fallbackColor: string;
  representation: Representation;
  selected: number | null;
  onSelect: (pos: number) => void;
  hoverLabel: (pos: number) => string;
}

type Viewer = ReturnType<typeof $3Dmol.createViewer>;

export default function MolViewer({ pdb, colors, fallbackColor, representation, selected, onSelect, hoverLabel }: Props) {
  const host = useRef<HTMLDivElement>(null);
  const viewer = useRef<Viewer | null>(null);
  const [error, setError] = useState<string | null>(null);
  const cb = useRef({ onSelect, hoverLabel });
  cb.current = { onSelect, hoverLabel };

  // create viewer + load model once per PDB
  useEffect(() => {
    if (!host.current) return;
    try {
      host.current.innerHTML = "";
      const v = $3Dmol.createViewer(host.current, { backgroundColor: "#0c0d0f", antialias: true });
      v.addModel(pdb, "pdb");
      v.zoomTo();
      viewer.current = v;
      setError(null);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    }
    const onResize = () => viewer.current?.resize();
    window.addEventListener("resize", onResize);
    return () => {
      window.removeEventListener("resize", onResize);
      viewer.current?.clear();
      viewer.current = null;
    };
  }, [pdb]);

  // styling
  useEffect(() => {
    const v = viewer.current;
    if (!v) return;
    v.removeAllSurfaces();
    v.removeAllLabels();
    v.setStyle({}, {});
    const colorfunc = (atom: { resi: number }) => colors.get(atom.resi)?.color ?? fallbackColor;
    if (representation === "cartoon") {
      v.setStyle({}, { cartoon: { colorfunc, thickness: 0.35, arrows: true } });
    } else if (representation === "spheres") {
      v.setStyle({}, { cartoon: { color: "#2a2e35", opacity: 0.35 } });
      v.setStyle({ atom: "CA" }, { cartoon: { color: "#2a2e35", opacity: 0.35 }, sphere: { colorfunc, radius: 1.15 } });
    } else {
      v.setStyle({}, { cartoon: { colorfunc, opacity: 0.25 } });
      v.addSurface($3Dmol.SurfaceType.VDW, { opacity: 0.92, colorfunc } as never, {});
    }
    if (selected !== null) {
      v.addStyle({ resi: selected }, { stick: { color: "#fbbf24", radius: 0.28 }, sphere: { color: "#fbbf24", radius: 0.6 } });
      v.addLabel(cb.current.hoverLabel(selected), {
        backgroundColor: "#121417", backgroundOpacity: 0.9, fontColor: "#fde68a", fontSize: 12,
        borderColor: "#fbbf24", borderThickness: 1, inFront: true,
      }, { resi: selected, atom: "CA" });
    }
    v.setClickable({}, true, (atom: { resi: number }) => cb.current.onSelect(atom.resi));
    let hoverLabel: unknown = null;
    v.setHoverable({}, true,
      (atom: { resi: number }) => {
        if (hoverLabel) v.removeLabel(hoverLabel as never);
        hoverLabel = v.addLabel(cb.current.hoverLabel(atom.resi), {
          backgroundColor: "#121417", backgroundOpacity: 0.85, fontColor: "#eceef1", fontSize: 11, inFront: true,
        }, { resi: atom.resi, atom: "CA" });
      },
      () => { if (hoverLabel) { v.removeLabel(hoverLabel as never); hoverLabel = null; } });
    v.render();
  }, [colors, fallbackColor, representation, selected]);

  // centre on selection
  useEffect(() => {
    const v = viewer.current;
    if (v && selected !== null) v.zoomTo({ resi: selected } as never, 600);
  }, [selected]);

  const exportPng = () => {
    const v = viewer.current;
    if (!v) return;
    const a = document.createElement("a");
    a.href = v.pngURI();
    a.download = "mutationatlas_structure.png";
    a.click();
  };
  const reset = () => { viewer.current?.zoomTo(); viewer.current?.render(); };

  return (
    <div className="relative h-full min-h-[420px] w-full overflow-hidden rounded-lg border border-ink-700 bg-ink-950">
      <div ref={host} className="absolute inset-0" data-testid="mol-viewer" aria-label="Interactive 3D structure viewer. Drag to rotate, scroll to zoom, click a residue to select it." />
      {error && <div className="absolute inset-0 grid place-items-center p-6 text-sm text-red-300">3D viewer error: {error}</div>}
      <div className="absolute right-2 top-2 flex gap-1.5">
        <button onClick={reset} className="rounded border border-ink-600 bg-ink-900/90 px-2 py-1 text-xs text-ink-200 hover:border-teal-500">Reset view</button>
        <button onClick={exportPng} className="rounded border border-ink-600 bg-ink-900/90 px-2 py-1 text-xs text-ink-200 hover:border-teal-500">Export PNG</button>
      </div>
    </div>
  );
}
