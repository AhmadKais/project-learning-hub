"""The Eigenfaces tab: what the model sees - the mean face, the first 16 eigenfaces, the variance."""
from tkinter import ttk

import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


class EigenfacesView(ttk.Frame):
    def __init__(self, master, controller):
        super().__init__(master, padding=10)
        self.controller = controller
        self.fig = Figure(figsize=(9, 5.2), dpi=90)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        self.refresh()

    def refresh(self):
        self.fig.clear()
        bundle = self.controller.bundle
        if bundle is None:
            self.fig.text(0.5, 0.5, "train a model first", ha="center")
            return self.canvas.draw_idle()
        pca = bundle.pca
        grid = self.fig.add_gridspec(3, 9)
        ax = self.fig.add_subplot(grid[0, 0])
        ax.imshow(pca.mean.reshape(64, 64), cmap="gray")
        ax.set_title("mean", fontsize=8)
        ax.axis("off")
        for i in range(min(16, pca.faces.shape[1])):
            ax = self.fig.add_subplot(grid[i // 8, 1 + i % 8])
            ax.imshow(pca.faces[:, i].reshape(64, 64), cmap="RdBu_r")
            ax.set_title(f"#{i + 1}", fontsize=8)
            ax.axis("off")
        ax = self.fig.add_subplot(grid[2, :])
        kept = np.cumsum(pca.values) / pca.total * 100
        ax.plot(range(1, len(kept) + 1), kept)
        ax.set_xlabel("components k")
        ax.set_ylabel("variance kept %")
        ax.set_title(f"k = {len(kept)} keeps {kept[-1]:.0f}% of the variance", fontsize=9)
        self.fig.tight_layout()
        self.canvas.draw_idle()
