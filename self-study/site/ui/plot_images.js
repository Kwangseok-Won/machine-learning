// Also inlined by the classroom archive loader. Only opt in ordinary plots:
// image processing examples, maps and heatmaps need their original values.
;(() => {
  const charts = new Set(
    (
      "add_d add_i arm6 arm_compare arm_pid_compare arm_points arm_poses astar_cost " +
      "banana body3d bounce cascade complementary cspace_arm cv_track derivative_kick " +
      "draw_heart draw_line dwa_fan dwa_vs_pp ekf_consistency ekf_ellipse ekf_paths " +
      "ellipse follow_estimate friction_cone gauss_product go_to_goal gyro_bias_kf " +
      "gyro_hist icp icp_traj ik2_two impact impedance light_break lqr_weights " +
      "mpc_constraints mppi_swingup nmpc_corridor odom_map p_only paths pointcloud " +
      "posegraph_tiny ppo_clip practice_angles pure_pursuit pwm_servo random_shooting " +
      "ros_point_robot sampling scan servo_loop sideways smoothing so101_watchdog " +
      "so101_wave step_metrics trace trapezoid windup workspace2 " +
      "timestep position_kp smooth fkpath lab_servo_loop lab_wave"
    ).split(" ")
  )

  // Map neutral pixels from ink to paper by luminance. Blend the original
  // colored strokes back in by chroma. SVG resolves the CSS tokens live,
  // including during zoom, without editing the PNG or rerunning Python.
  function install() {
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg")
    svg.setAttribute("aria-hidden", "true")
    svg.style.cssText = "position:absolute;width:0;height:0;pointer-events:none"
    svg.innerHTML = `<defs>
      <filter id="study-plot" color-interpolation-filters="sRGB">
        <feFlood style="flood-color:var(--snav-ink)" result="ink"/>
        <feFlood style="flood-color:var(--snav-soft)" result="paper"/>
        <feColorMatrix in="SourceGraphic" type="luminanceToAlpha" result="light"/>
        <feComposite in="paper" in2="light" operator="in"/>
        <feComposite in2="ink" operator="over" result="neutral"/>
        <feColorMatrix in="SourceGraphic" type="saturate" values="0"/>
        <feBlend in2="SourceGraphic" mode="difference"/>
        <feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  4 4 4 0 0" result="chroma"/>
        <feComposite in="SourceGraphic" in2="ink" operator="arithmetic" k2=".8" k3=".2"/>
        <feComposite in2="chroma" operator="in"/>
        <feComposite in2="neutral" operator="over"/>
        <feComposite in2="SourceAlpha" operator="in"/>
      </filter>
    </defs>`
    document.body.append(svg)
  }

  // The four original notebook cells below produce seven ordinary scatter
  // and line plots. An edited cell may instead be displaying an image.
  const notebookCharts = new Set([
    "nb-2026-09-23-c28",
    "nb-2026-10-06-c14",
    "nb-2026-10-06-c15",
    "nb-2026-10-07-c0",
  ])
  const saved = 'img[src^="img/"], .cell.code .figs img'
  function show(img) {
    if (!(img instanceof HTMLImageElement)) return
    if (img.id === "lbImg") {
      const source = [...document.querySelectorAll("#gallery img")].find(
        (item) => item.src === img.src
      )
      img.style.filter = source?.style.filter || ""
      return
    }
    if (img.matches(".cell.code .figs img, .cell.code .live img.fig")) {
      const cell = img.closest(".cell.code")
      if (!notebookCharts.has(cell.id)) return
      const edit = cell.querySelector("textarea.src-edit")
      if (
        img.closest(".live") &&
        edit &&
        edit.value !== cell.querySelector("pre.nbcode").textContent
      )
        return
    } else if (img.matches('#gallery img, img[src^="img/"]')) {
      const name = (img.closest("#gallery") ? img.alt : img.src)
        .split("/")
        .pop()
      if (!name.endsWith(".png") || !charts.has(name.slice(0, -4))) return
    } else if (!img.hasAttribute("data-study-plot")) return
    if (!document.getElementById("study-plot")) install()
    img.style.filter = "url(#study-plot)"
  }
  document.addEventListener("load", (event) => show(event.target), true)
  // The editor defers loading, so cached chapter images may already be ready.
  document.querySelectorAll(saved).forEach(show)
})()
