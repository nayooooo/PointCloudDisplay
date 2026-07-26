import logging
import threading

from flask import Flask, render_template
from flask_socketio import SocketIO, emit


class Server:
    """Real-time point cloud web display server.

    The server runs in a background thread. Callers push data frames with
    :meth:`push`, and all connected browser clients receive the frame over
    WebSocket and render it immediately.

    Parameters
    ----------
    coord_mode : str
        ``'spherical'`` or ``'cartesian'``. Selects how the client parses the
        ``range_or_x``, ``azimath_or_y`` and ``elevation_or_z`` fields.
    host : str
        Interface to bind, e.g. ``'0.0.0.0'``.
    port : int
        TCP port to listen on.
    angle_unit : str, optional
        Unit for spherical angles: ``'deg'`` (default) or ``'rad'``.
    velocity_scale : float, optional
        Scale factor applied to velocity arrows in the 3D view (default 1.0).
    """

    def __init__(self, coord_mode, host, port, angle_unit='deg', velocity_scale=1.0):
        if coord_mode not in ('spherical', 'cartesian'):
            raise ValueError("coord_mode must be 'spherical' or 'cartesian'")
        if angle_unit not in ('deg', 'rad'):
            raise ValueError("angle_unit must be 'deg' or 'rad'")

        self.coord_mode = coord_mode
        self.host = host
        self.port = int(port)
        self.angle_unit = angle_unit
        self.velocity_scale = float(velocity_scale)

        self.app = Flask(__name__, template_folder='templates')
        self.app.logger.setLevel(logging.WARNING)
        self.socketio = SocketIO(
            self.app,
            async_mode='threading',
            cors_allowed_origins='*',
        )

        self._thread = None
        self._setup_routes()

    def _setup_routes(self):
        @self.app.route('/')
        def index():
            return render_template('index.html')

        @self.socketio.on('connect')
        def on_connect():
            emit('config', {
                'coord_mode': self.coord_mode,
                'angle_unit': self.angle_unit,
                'velocity_scale': self.velocity_scale,
            })

    def start(self):
        """Start the Flask/SocketIO server in a daemon thread."""
        if self._thread is not None:
            return

        self._thread = threading.Thread(
            target=self.socketio.run,
            args=(self.app,),
            kwargs={
                'host': self.host,
                'port': self.port,
                'use_reloader': False,
                'log_output': False,
            },
            daemon=True,
        )
        self._thread.start()

    def push(self, data):
        """Push a data frame to every connected client.

        Parameters
        ----------
        data : dict
            Data frame with keys ``Type``, ``Flag``, ``TotalLength`` and
            ``Point``. ``Point`` is a list of point dictionaries.
        """
        if not isinstance(data, dict):
            raise TypeError('data must be a dict')
        self.socketio.emit('data', data)
