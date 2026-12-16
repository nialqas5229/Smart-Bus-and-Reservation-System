"""Manager for modification flow navigation stack."""

class ModificationNavigationManager:
    def __init__(self, navigate_callback):
        self._stack = []
        self._navigate = navigate_callback

    def push(self, page: str, context: dict = None):
        """Push a page onto the stack and navigate to it."""
        context = context or {}
        # Prevent redundant consecutive pushes of the same page
        if self._stack and self._stack[-1]["page"] == page:
            self._stack[-1]["context"] = context
        else:
            self._stack.append({"page": page, "context": context})
        self._navigate(page, context)

    def pop(self):
        """Pop the current page and navigate to the previous one."""
        if len(self._stack) > 1:
            self._stack.pop()
            prev = self._stack[-1]
            self._navigate(prev["page"], prev["context"])
        else:
            self.clear()

    def clear(self):
        """Clear the entire modification stack."""
        self._stack.clear()

    def current(self):
        """Return the current page at the top of the stack."""
        return self._stack[-1] if self._stack else None