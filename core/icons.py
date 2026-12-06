"""Small line icons (SVG, 24 x 24) used on the pages and in the hero."""

ICON = {
    "heart": '<path d="M12 21s-7.5-4.6-9.6-9.2C.9 8.4 3 4.5 6.6 4.5c2.2 0 3.7 1.3 4.4 2.6.7-1.3 2.2-2.6 4.4-2.6 3.6 0 5.7 3.9 4.2 7.3C19.5 16.4 12 21 12 21z" fill="currentColor"/>',
    "bulb": '<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-3.6 10.8c.7.6 1.1 1.4 1.1 2.2h5c0-.8.4-1.6 1.1-2.2A6 6 0 0 0 12 3z" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
    "list": '<path d="M4 6h2M4 12h2M4 18h2M9 6h11M9 12h11M9 18h11" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/>',
    "gear": '<circle cx="12" cy="12" r="3.2" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.3 5.3l2.1 2.1M16.6 16.6l2.1 2.1M5.3 18.7l2.1-2.1M16.6 7.4l2.1-2.1" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
    "shield": '<path d="M12 2.5l8 3v6c0 5-3.4 8.6-8 10-4.6-1.4-8-5-8-10v-6l8-3z" fill="none" stroke="currentColor" stroke-width="2"/><path d="M8.3 12.2l2.5 2.5 4.9-5" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/>',
    "eye": '<path d="M1.5 12S5.5 5 12 5s10.5 7 10.5 7-4 7-10.5 7S1.5 12 1.5 12z" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="3.3" fill="currentColor"/>',
    "baby": '<circle cx="12" cy="12" r="8.5" fill="none" stroke="currentColor" stroke-width="2"/><ellipse cx="12" cy="12" rx="4.5" ry="5.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-dasharray="2 1.6"/>',
    "wave": '<path d="M3 17c2-6 4-6 6 0s4 6 6 0 4-6 6 0" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><path d="M6 5h12l-2 6H8z" fill="currentColor"/>',
    "frame": '<path d="M4 8V4h4M16 4h4v4M20 16v4h-4M8 20H4v-4" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/><path d="M8.5 12.2l2.4 2.4 4.6-4.8" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/>',
    "angle": '<path d="M4 19L19 6M4 19h16" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/><path d="M11 19a7 7 0 0 0-2-5" fill="none" stroke="currentColor" stroke-width="2"/>',
    "pulse": '<path d="M2 12h4l2.5-6 4 12 3-8 2 2h4.5" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>',
    "mother": '<circle cx="12" cy="6" r="3" fill="currentColor"/><path d="M7 21v-5c0-3 2-6 5-6s5 3 5 6v5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="14.2" cy="16" r="2.6" fill="currentColor"/>',
    "report": '<rect x="5" y="3" width="14" height="18" rx="2" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="9" cy="8" r="1.4" fill="currentColor"/><circle cx="9" cy="12" r="1.4" fill="currentColor"/><circle cx="9" cy="16" r="1.4" fill="currentColor"/><path d="M12 8h4M12 12h4M12 16h4" stroke="currentColor" stroke-width="1.8"/>',
    "phone": '<rect x="6.5" y="2.5" width="11" height="19" rx="2.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M10.5 18.5h3" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
    "chip": '<rect x="6" y="6" width="12" height="12" rx="2" fill="none" stroke="currentColor" stroke-width="2"/><path d="M9 2.5v3M15 2.5v3M9 18.5v3M15 18.5v3M2.5 9h3M2.5 15h3M18.5 9h3M18.5 15h3" stroke="currentColor" stroke-width="2"/><text x="12" y="14.6" font-size="6.5" text-anchor="middle" fill="currentColor" font-family="Poppins, sans-serif" font-weight="800">AI</text>',
    "lights": '<rect x="7" y="2" width="10" height="20" rx="3" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="7" r="2.2" fill="#d93025"/><circle cx="12" cy="12" r="2.2" fill="#f2a900"/><circle cx="12" cy="17" r="2.2" fill="#1e8e3e"/>',
    "nosex": '<circle cx="12" cy="12" r="8.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M6 18L18 6" stroke="currentColor" stroke-width="2"/>',
    "lock": '<rect x="5" y="10.5" width="14" height="10" rx="2" fill="none" stroke="currentColor" stroke-width="2"/><path d="M8 10.5V7.5a4 4 0 0 1 8 0v3" fill="none" stroke="currentColor" stroke-width="2"/>',
    "doctor": '<path d="M6 3v6a6 6 0 0 0 12 0V3" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 15v2.5a3.5 3.5 0 0 0 7 0V15" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="19" cy="13" r="2" fill="currentColor"/>',
    "speaker": '<path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z" fill="currentColor"/><path d="M15.5 8.5a5 5 0 0 1 0 7M18.3 6a8.5 8.5 0 0 1 0 12" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
    "pdf": '<path d="M6 2.5h8l4.5 4.5v14.5H6z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M14 2.5V7h4.5" fill="none" stroke="currentColor" stroke-width="2"/><text x="12.2" y="17" font-size="5.6" text-anchor="middle" fill="currentColor" font-family="Poppins, sans-serif" font-weight="800">PDF</text>',
}


def svg(name: str, size: str = "100%", color: str = "currentColor") -> str:
    return (f'<svg viewBox="0 0 24 24" style="width:{size};height:{size};color:{color}" '
            f'xmlns="http://www.w3.org/2000/svg">{ICON[name]}</svg>')
