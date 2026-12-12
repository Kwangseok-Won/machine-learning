import React, { useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import { Canvas, useThree } from "@react-three/fiber";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { scenes } from "./Scenes.jsx";

const home = { position: [3.7, -6.2, 4.4], up: [0, 0, 1], fov: 38 };

function Orbit({ orbit }) {
  const { camera, gl, invalidate } = useThree();
  useEffect(() => {
    const controller = new OrbitControls(camera, gl.domElement);
    controller.enablePan = false;
    // Leave the wheel to the document when scrolling through a lecture.
    controller.enableZoom = false;
    controller.addEventListener("change", invalidate);
    orbit.current = controller;
    return () => {
      controller.removeEventListener("change", invalidate);
      controller.dispose();
      orbit.current = null;
    };
  }, [camera, gl, invalidate, orbit]);
  return null;
}

class GraphicsBoundary extends React.Component {
  state = { failed: false };
  static getDerivedStateFromError() {
    return { failed: true };
  }
  render() {
    if (this.state.failed) return <p role="status">3D 화면을 열 수 없습니다. WebGL 2 지원 여부를 확인하세요.</p>;
    return this.props.children;
  }
}

function Figure({ scene, title }) {
  const { controls: fields, evaluate } = scenes[scene];
  const defaults = () => Object.fromEntries(fields.map(field => [field.key, field.initial]));
  const [values, setValues] = useState(defaults);
  const { text, model } = evaluate(values);
  const [visible, setVisible] = useState(false);
  const orbit = useRef(null);
  const viewport = useRef(null);

  // Keep the values but release the WebGL context when a slide leaves view.
  useEffect(() => {
    const observer = new IntersectionObserver(([entry]) => setVisible(entry.isIntersecting), {
      rootMargin: "100px 0px",
    });
    observer.observe(viewport.current);
    return () => observer.disconnect();
  }, []);

  function rotate(event) {
    const step = Math.PI / 18;
    const turn = { ArrowLeft: [-step, 0], ArrowRight: [step, 0], ArrowUp: [0, step], ArrowDown: [0, -step] };
    if (!orbit.current || !turn[event.key]) return;
    event.preventDefault();
    const [left, up] = turn[event.key];
    orbit.current.rotateLeft(left);
    orbit.current.rotateUp(up);
    orbit.current.update();
  }

  return <>
    <div className="fig-stage" ref={viewport} tabIndex={0} role="group"
      aria-label={title + ". 드래그하거나 방향키를 눌러 회전합니다."} onKeyDown={rotate}>
      <GraphicsBoundary>
        {visible && <Canvas camera={home} dpr={[1.5, 2]} frameloop="demand"
          fallback={<p>3D 실습에는 WebGL 2가 필요합니다.</p>}>
          <color attach="background" args={["#f1f6fa"]} />
          <hemisphereLight intensity={1.65} color="#fff" groundColor="#b4c6d8" />
          <directionalLight position={[4, -3, 7]} intensity={2.1} />
          <directionalLight position={[-3, 1, 2]} intensity={0.85} />
          <Orbit orbit={orbit} />
          {model}
        </Canvas>}
      </GraphicsBoundary>
    </div>
    <div className="fig-actions">
      <span>드래그 · 방향키로 회전</span>
      <button type="button" onClick={() => {
        setValues(defaults());
        orbit.current?.reset();
      }}>초기화</button>
    </div>
    {fields.map(({ key, label, min, max, step, unit }) =>
      <label key={key} className="fig-field">
        <span>{label}</span>
        <input type="range" min={min} max={max} step={step} value={values[key]}
          aria-label={label} aria-valuetext={values[key] + (unit ?? "")}
          onChange={event => setValues({ ...values, [key]: event.target.valueAsNumber })} />
        <output>{values[key]}{unit}</output>
      </label>
    )}
    <p className="fig-readout">{text}</p>
  </>;
}

for (const container of document.querySelectorAll(".fig-interactive")) {
  const { scene } = container.dataset;
  const title = container.closest("figure").querySelector("h3").textContent;
  createRoot(container).render(<Figure scene={scene} title={title} />);
}
