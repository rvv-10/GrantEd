import 'react'

// Lets a `style` prop set a CSS variable, which a stylesheet then uses.
declare module 'react' {
  interface CSSProperties {
    [variable: `--${string}`]: string | number | undefined
  }
}
