"use client"

import {
  autoUpdate,
  flip,
  hide,
  offset,
  shift,
  useFloating,
} from "@floating-ui/react-dom"
import { Info, X } from "lucide-react"
import {
  cloneElement,
  useEffect,
  useId,
  useRef,
  useState,
  type HTMLAttributes,
  type ReactElement,
  type ReactNode,
} from "react"
import { createPortal } from "react-dom"
import styles from "./tooltip.module.css"

const position = {
  strategy: "fixed" as const,
  placement: "top" as const,
  middleware: [
    offset(8),
    flip({ padding: 10 }),
    shift({ padding: 10 }),
    hide(),
  ],
  whileElementsMounted: autoUpdate,
}

type Trigger = HTMLAttributes<HTMLElement> & { disabled?: boolean }

// Keep the original link or button in the grid and its accessible name intact.
// Mount the positioning observers only while a hint is actually being shown.
export function Tooltip({
  label,
  children,
}: {
  label: string
  children: ReactElement<Trigger>
}) {
  const id = useId()
  const [anchor, setAnchor] = useState<HTMLElement | null>(null)
  const timer = useRef<number | undefined>(undefined)
  const props = children.props

  function cancel() {
    window.clearTimeout(timer.current)
  }
  function close() {
    cancel()
    setAnchor(null)
  }
  function leave() {
    cancel()
    // Give the pointer time to cross the gap from trigger to tooltip.
    timer.current = window.setTimeout(close, 120)
  }
  useEffect(() => {
    if (!anchor) return cancel
    function keydown(event: KeyboardEvent) {
      if (event.key === "Escape") close()
    }
    document.addEventListener("keydown", keydown)
    return () => {
      cancel()
      document.removeEventListener("keydown", keydown)
    }
  }, [anchor])

  const trigger = cloneElement(children, {
    title: props.disabled ? (props.title ?? label) : undefined,
    "aria-describedby":
      anchor && props["aria-label"] !== label
        ? [props["aria-describedby"], id].filter(Boolean).join(" ")
        : props["aria-describedby"],
    onPointerEnter(event) {
      props.onPointerEnter?.(event)
      if (event.pointerType === "touch" || event.buttons || props.disabled)
        return
      cancel()
      const target = event.currentTarget
      timer.current = window.setTimeout(() => setAnchor(target), 300)
    },
    onPointerLeave(event) {
      props.onPointerLeave?.(event)
      leave()
    },
    onPointerDown(event) {
      close()
      props.onPointerDown?.(event)
    },
    onFocus(event) {
      props.onFocus?.(event)
      if (event.currentTarget.matches(":focus-visible")) {
        cancel()
        setAnchor(event.currentTarget)
      }
    },
    onBlur(event) {
      close()
      props.onBlur?.(event)
    },
    onClick(event) {
      close()
      props.onClick?.(event)
    },
  })

  return (
    <>
      {trigger}
      {anchor &&
        !props.disabled &&
        createPortal(
          <Hint
            anchor={anchor}
            id={id}
            onPointerEnter={cancel}
            onPointerLeave={leave}
          >
            {label}
          </Hint>,
          anchor.closest(".portal, .reader") ?? document.body
        )}
    </>
  )
}

function Hint({
  anchor,
  ...props
}: HTMLAttributes<HTMLDivElement> & { anchor: HTMLElement }) {
  const { refs, floatingStyles, isPositioned, middlewareData } = useFloating({
    ...position,
    elements: { reference: anchor },
  })
  return (
    <div
      {...props}
      role="tooltip"
      className={styles.hint}
      ref={refs.setFloating}
      style={{
        ...floatingStyles,
        visibility:
          !isPositioned || middlewareData.hide?.referenceHidden
            ? "hidden"
            : "visible",
      }}
    />
  )
}

// Native popovers provide top-layer rendering, light dismissal and Escape.
// Only the placement is handled by Floating UI.
export function InfoPopover({
  label,
  children,
}: {
  label: string
  children: ReactNode
}) {
  const id = useId()
  const [open, setOpen] = useState(false)
  const { refs, floatingStyles, isPositioned } = useFloating({
    ...position,
    open,
  })
  useEffect(() => {
    if (open && isPositioned) {
      refs.floating.current?.focus({ preventScroll: true })
    }
  }, [open, isPositioned, refs])
  return (
    <>
      <button
        type="button"
        ref={refs.setReference}
        className={styles.info}
        popoverTarget={id}
        aria-label={label}
        aria-haspopup="dialog"
        aria-controls={id}
        aria-expanded={open}
      >
        <Info size={17} aria-hidden="true" />
      </button>
      <div
        className={styles.panel}
        popover="auto"
        role="dialog"
        tabIndex={-1}
        aria-labelledby={id + "-label"}
        aria-describedby={id + "-body"}
        id={id}
        onToggle={(event) => setOpen(event.newState === "open")}
        ref={open ? refs.setFloating : null}
        style={{
          ...floatingStyles,
          visibility: isPositioned ? "visible" : "hidden",
        }}
      >
        <div className={styles.heading}>
          <strong id={id + "-label"}>{label}</strong>
          <button
            type="button"
            aria-label="도움말 닫기"
            popoverTarget={id}
            popoverTargetAction="hide"
          >
            <X size={17} aria-hidden="true" />
          </button>
        </div>
        <div id={id + "-body"}>{children}</div>
      </div>
    </>
  )
}
