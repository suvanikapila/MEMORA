
import logo from '../../assets/memora-logo.svg'

interface LogoProps {
    size?: number
    showText?: boolean
    inverted?: boolean
}

export default function Logo({
    size = 44,
    showText = true,
    inverted = false,
}: LogoProps) {
    return (
        <div className="flex items-center gap-3 select-none">
            <img
                src={logo}
                alt="MEMORA logo"
                width={size}
                height={size}
                className="shrink-0"
            />

            {showText && (
                <span
                    className="font-display font-extrabold tracking-[-0.06em]"
                    style={{
                        fontSize: size * 0.65,
                        color: inverted
                            ? '#F8F5EE'
                            : 'var(--text-primary)',
                    }}
                >
                    memora
                    <span style={{ color: 'var(--coral)' }}>.</span>
                </span>
            )}
        </div>
    )
}
