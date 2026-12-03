"""Image component with onError support and referrerPolicy for external product photos."""

import reflex as rx


class ProductImg(rx.el.Img):
    """HTML <img> element with on_error event trigger support."""

    def get_event_triggers(self) -> dict:
        triggers = super().get_event_triggers()
        triggers["on_error"] = lambda: []
        return triggers


def product_img(
    src: rx.Var[str] | str,
    alt: rx.Var[str] | str,
    on_error,
) -> rx.Component:
    """Render a lazy-loaded, no-referrer product image with object-fit contain."""
    return ProductImg.create(
        src=src,
        alt=alt,
        loading="lazy",
        referrer_policy="no-referrer",
        on_error=on_error,
        style={
            "width": "100%",
            "height": "100%",
            "objectFit": "contain",
            "display": "block",
        },
    )
