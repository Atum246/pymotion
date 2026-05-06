"""Group — container for multiple elements with shared transforms."""

from __future__ import annotations

from typing import List, Optional, Tuple

from PIL import Image as PILImage

from pymotion.core.element import Element


class Group(Element):
    """A group that contains multiple child elements with shared transforms.

    Groups allow you to organize elements and apply transforms/effects to all children at once.
    """

    def __init__(
        self,
        x: float = 0,
        y: float = 0,
        width: float = 1920,
        height: float = 1080,
        anchor: str = "top-left",
        z_index: int = 0,
        name: str = "",
        clip: bool = False,
        **kwargs,
    ):
        super().__init__(x=x, y=y, width=width, height=height, anchor=anchor, z_index=z_index, name=name, **kwargs)
        self.clip = clip
        self._layout: Optional[str] = None
        self._layout_gap: float = 0
        self._layout_padding: Tuple[float, float, float, float] = (0, 0, 0, 0)
        self._layout_align: str = "start"
        self._layout_justify: str = "start"

    def set_layout(
        self,
        mode: str = "vertical",
        gap: float = 0,
        padding: Tuple[float, float, float, float] = (0, 0, 0, 0),
        align: str = "start",
        justify: str = "start",
    ) -> Group:
        """Set auto-layout mode: horizontal, vertical, grid.

        Args:
            mode: 'horizontal', 'vertical', or 'grid'
            gap: Space between items in pixels
            padding: (top, right, bottom, left)
            align: Cross-axis alignment: start, center, end, stretch
            justify: Main-axis alignment: start, center, end, space-between, space-around, space-evenly
        """
        self._layout = mode
        self._layout_gap = gap
        self._layout_padding = padding
        self._layout_align = align
        self._layout_justify = justify
        return self

    def add(self, child: Element) -> Group:
        """Add a child element to this group."""
        return self.add_child(child)

    def remove(self, child: Element) -> Group:
        """Remove a child element from this group."""
        return self.remove_child(child)

    def _apply_layout(self, time: float) -> None:
        """Apply auto-layout positioning to children."""
        if self._layout is None:
            return

        pt, pr, pb, pl = self._layout_padding
        children = [c for c in self._children if c.is_visible_at(time)]
        if not children:
            return

        if self._layout == "vertical":
            self._apply_vertical_layout(children, time, pt, pr, pb, pl)
        elif self._layout == "horizontal":
            self._apply_horizontal_layout(children, time, pt, pr, pb, pl)

    def _apply_vertical_layout(self, children: List[Element], time: float, pt: float, pr: float, pb: float, pl: float) -> None:
        y_offset = pt
        group_w, group_h = self.get_size(time)
        available_h = group_h - pt - pb

        for child in children:
            cw, ch = child.get_size(time)

            # Align (cross-axis = horizontal)
            if self._layout_align == "center":
                child.x.set(pl + (group_w - pl - pr - cw) / 2)
            elif self._layout_align == "end":
                child.x.set(group_w - pr - cw)
            else:
                child.x.set(pl)

            child.y.set(y_offset)
            y_offset += ch + self._layout_gap

    def _apply_horizontal_layout(self, children: List[Element], time: float, pt: float, pr: float, pb: float, pl: float) -> None:
        x_offset = pl
        group_w, group_h = self.get_size(time)

        for child in children:
            cw, ch = child.get_size(time)

            # Align (cross-axis = vertical)
            if self._layout_align == "center":
                child.y.set(pt + (group_h - pt - pb - ch) / 2)
            elif self._layout_align == "end":
                child.y.set(group_h - pb - ch)
            else:
                child.y.set(pt)

            child.x.set(x_offset)
            x_offset += cw + self._layout_gap

    def _render_content(self, time: float, size: Tuple[int, int]) -> Optional[PILImage.Image]:
        self._apply_layout(time)

        w, h = size
        if w <= 0 or h <= 0:
            return None

        frame = PILImage.new("RGBA", (w, h), (0, 0, 0, 0))

        for child in sorted(self._children, key=lambda c: c.z_index):
            if not child.is_visible_at(time):
                continue

            child_frame = child.render(time)
            cx, cy = child.get_position(time)
            ax, ay = child.get_anchor_offset(time)
            px = int(cx - ax)
            py = int(cy - ay)

            if self.clip:
                # Clip to group bounds
                if px + child_frame.width < 0 or py + child_frame.height < 0:
                    continue
                if px >= w or py >= h:
                    continue

            if child_frame.mode == "RGBA":
                frame.alpha_composite(child_frame, (max(0, px), max(0, py)))
            else:
                frame.paste(child_frame, (px, py))

        return frame

    def __repr__(self) -> str:
        return f"Group(name={self.name!r}, children={len(self._children)}, layout={self._layout!r})"
