import { useTheme } from '../app/theme'
import light from '@brand/fintrix-light.svg'
import dark from '@brand/fintrix-dark.svg'
import footer from '@brand/fintrix-footer.svg'
import icon from '@brand/fintrix-icon.svg'

export function FintrixLogo({ variant = 'wordmark' }: { variant?: 'wordmark' | 'footer' | 'icon' }) {
  const theme = useTheme()
  const src = { wordmark: theme.dark ? dark : light, footer, icon }[variant]
  return <img className={variant} src={src} alt={variant === 'footer' ? 'Fintrix by Ceytrix' : 'Fintrix'} />
}
