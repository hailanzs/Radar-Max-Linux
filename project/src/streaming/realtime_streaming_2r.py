import sys
import warnings
warnings.simplefilter("ignore", UserWarning)
sys.coinit_flags = 2

import time
import numpy as np

from scipy.interpolate import RegularGridInterpolator
from multiprocessing import Process, Queue
from direct.showbase.ShowBase import ShowBase
from direct.task import Task

import matplotlib
matplotlib.use('Qt5Agg')  # Use TkAgg backend for interactive plotting
import matplotlib.pyplot as plt
plt.style.use('seaborn-v0_8-dark')

from panda3d.core import loadPrcFileData
loadPrcFileData('', 'window-type none')   # no native GL window

from PyQt5 import QtWidgets

from .prod_dca import producer_real_time_1843
from visualization.visualization import configure_ax_bf, configure_ax_db, configure_ax_gtrack, update_ax_gtrack
from utils.utils import cart2pol


def consumer(q1, q2, cfg_radar):
    """
    Consumer function that processes data from two queues, performs beamforming,

    Parameters
    ----------
    q1 : Queue
        The first queue containing radar data.
    q2 : Queue
        The second queue containing radar data.
    cfg_radar : dict
        Configuration dictionary for the radar, including parameters like phi, range indices, and offsets.
    cfg_gtrack : dict
        Configuration dictionary for the GTrack module, including parameters like minimum SNR threshold.
    """
    app = MyApp(q1, q2, cfg_radar)
    app.run()


class MyApp(ShowBase):
    """
    MyApp class that extends ShowBase to create a Panda3D application for real-time radar data visualization.
    """
    def __init__(self, queue_1, queue_2, cfg_radar):
        ShowBase.__init__(self)
        self.q1 = queue_1
        self.q2 = queue_2
        self.latest_msg = {}
        self.msg_count = set()

        self.phi = cfg_radar["phi"]
        self.r_idxs = cfg_radar["range_idx"]

        self.fig = plt.figure(figsize=(6, 6))
        self.ax = self.fig.add_subplot(111, projection='polar')
        self.im = configure_ax_bf(self.ax, self.phi, self.r_idxs)

        self.fig_2 = plt.figure(figsize=(6, 6))
        self.ax_2 = self.fig_2.add_subplot(111, projection='polar')
        self.im_2 = configure_ax_bf(self.ax_2, self.phi, self.r_idxs)

        self.taskMgr.add(self.updateTask, "updateTask")

    def updateTask(self, task):
        """
        Update task that processes the radar data from the queues, performs beamforming,

        Parameters
        ----------
        task : Task (unused)
            The task object provided by Panda3D's task manager.
        """

        try:
            for pid, q in enumerate((self.q1, self.q2)):
                while not q.empty():
                    msg = q.get_nowait()
                    if msg[0] == 'bev':
                        self.latest_msg[pid] = msg[1]
                        self.msg_count.add(pid)

        except:
            pass


        # Check if we have received a new messages from both producers
        if self.msg_count == {0, 1}:
            # Unpack the latest message
            bf_1 = self.latest_msg[0]
            bf_2 = self.latest_msg[1]

            # Normalize the output_1
            to_plot = np.abs(bf_1)
            to_plot /= np.max(to_plot)
            to_plot = to_plot ** 8

            # Normalize the output_2
            to_plot_2 = np.abs(bf_2)
            to_plot_2 /= np.max(to_plot_2)
            to_plot_2 = to_plot_2 ** 8

            # Update the beamforming plot
            self.im.set_array(to_plot.ravel())
            self.im_2.set_array(to_plot_2.ravel())

            # Update the figure
            self.fig.canvas.draw_idle()
            self.fig_2.canvas.draw_idle()

            # Redraw the canvas
            QtWidgets.QApplication.processEvents()

            plt.pause(0.001)

        return Task.cont


def main(cfg_radar, cfg_cfar):
    """
    Main function to start the real-time radar streaming and processing.

    Parameters
    ----------
    cfg_radar : dict
        Configuration dictionary for the radar, including parameters like phi, range indices, and offsets.
    cfg_gtrack : dict
        Configuration dictionary for the GTrack module, including parameters like minimum SNR threshold.
    cfg_cfar : dict
        Configuration dictionary for the CFAR processing, including parameters like window size and guard size.
    """

    # Set up the queues
    q_main_1 = Queue(maxsize=1)  # ❗️ Only keep latest
    q_main_2 = Queue(maxsize=1)

    # Create producer and consumer processes
    producers = [
        Process(target=producer_real_time_1843,args=(q_main_1, cfg_radar, cfg_cfar, 4096, 4098, "192.168.33.30", "192.168.33.180"), daemon=True),
        Process(target=producer_real_time_1843, args=(q_main_2, cfg_radar, cfg_cfar, 4099, 5000, "192.168.33.32", "192.168.33.182"), daemon=True)]
    consumers = [Process(target=consumer, args=(q_main_1, q_main_2, cfg_radar), daemon=True)]

    # Start the producer and consumer processes
    for p in producers: p.start()
    for c in consumers: c.start()

    print("✅ Streaming started.")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        for p in producers: p.terminate()
        for c in consumers: c.terminate()
        for p in producers: p.join()
        for c in consumers: c.join()
        print("✅ Shutdown complete.")

