import { definePreset } from '@primeuix/themes'
import Aura from '@primeuix/themes/aura'

const escalaTealGratiaCare = {
  50: 'color-mix(in srgb, var(--gc-teal-principal) 8%, var(--gc-superficie))',
  100: 'color-mix(in srgb, var(--gc-teal-principal) 16%, var(--gc-superficie))',
  200: 'color-mix(in srgb, var(--gc-teal-principal) 32%, var(--gc-superficie))',
  300: 'color-mix(in srgb, var(--gc-teal-principal) 56%, var(--gc-teal-claro))',
  400: 'color-mix(in srgb, var(--gc-teal-principal) 78%, var(--gc-teal-claro))',
  500: 'var(--gc-teal-principal)',
  600: 'color-mix(in srgb, var(--gc-teal-principal) 88%, var(--gc-azul-institucional))',
  700: 'color-mix(in srgb, var(--gc-teal-principal) 76%, var(--gc-azul-institucional))',
  800: 'color-mix(in srgb, var(--gc-teal-principal) 62%, var(--gc-azul-institucional))',
  900: 'color-mix(in srgb, var(--gc-teal-principal) 46%, var(--gc-azul-institucional))',
  950: 'color-mix(in srgb, var(--gc-teal-principal) 32%, var(--gc-azul-institucional))',
}

const temaGratiaCare = definePreset(Aura, {
  semantic: {
    primary: escalaTealGratiaCare,
    colorScheme: {
      light: {
        primary: {
          color: '{primary.500}',
          contrastColor: 'var(--gc-superficie)',
          hoverColor: '{primary.600}',
          activeColor: '{primary.700}',
        },
      },
    },
  },
})

export default temaGratiaCare
