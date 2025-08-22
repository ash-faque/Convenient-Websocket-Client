
import socket
import threading


class Simulator:
    def __init__(self):
        self.client_socket = None
        self.running = False
        self.listener_thread = None
        self.message_callback = None  # Callback function to handle incoming messages

    def connect(self, host: str = "127.0.0.1", port: int = 3435) -> str:
        """
        Establishes a connection to the server.
        """
        try:
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect((host, port))
            self.running = True
            self.start_listener_thread()
            return "Connected to the server successfully."
        except Exception as e:
            raise ConnectionError(f"Failed to connect to server: {e}")

    def start_listener_thread(self):
        """
        Starts a thread to listen for incoming messages from the server.
        """
        self.listener_thread = threading.Thread(target=self.listen_to_server, daemon=True)
        self.listener_thread.start()

    def listen_to_server(self):
        """
        Continuously listens for messages from the server and invokes the callback.
        """
        while self.running:
            try:
                response = self.receive_response()
                if response and self.message_callback:
                    self.message_callback(response)  # Pass the response to the callback
            except IOError:
                self.running = False
                break

    def send_command(self, command: str) -> str:
        """
        Sends a raw command to the server.
        """
        if not self.client_socket:
            raise ConnectionError("No connection to the server. Please connect first.")
        try:
            self.client_socket.sendall(command.encode('utf-8'))
            return f"Command sent: {command}"
        except Exception as e:
            raise IOError(f"Failed to send command: {e}")
        
    def receive_response(self) -> str:
        """
        Receives a response from the server.
        """
        if not self.client_socket:
            raise ConnectionError("No connection to the server. Please connect first.")
        try:
            # Receive response data (buffer size is 1024 bytes)
            response = self.client_socket.recv(1024)
            if not response:
                raise IOError("Connection closed by the server.")
            return response.decode('utf-8')  # Ensure that this returns a string
        except Exception as e:
            raise IOError(f"Failed to receive response: {e}")



    def set_message_callback(self, callback):
        """
        Sets the callback function to handle incoming messages.
        """
        self.message_callback = callback

    def disconnect(self):
        """
        Closes the connection to the server and stops the listener thread.
        """
        self.running = False
        if self.listener_thread:
            self.listener_thread.join()
        if self.client_socket:
            self.client_socket.close()
            self.client_socket = None
            return "Disconnected from the server."
        return "No active connection to disconnect."

    def send_acceleration(self, acceleration: float) -> str:
        """
        Sends an acceleration command to the server.

        Args:
            acceleration (float): Acceleration value

        Returns:
            str: Confirmation message.
        """
        command = f"acceleration:{acceleration:.1f}"
        return self.send_command(command)


    def send_brake(self, brake: float) -> str:
        """
        Just like send_acceleration but for brake
        
        Args:
            brake (float): Brake value

        Returns:
            str: Confirmation message.
        """
        command = f"brake:{brake:.1f}"
        return self.send_command(command)
    
    
    def send_cruise_control(self, active: bool) -> str:
        """
        Sends a cruise control command to the server.

        Args:
            active (bool): True to activate cruise control, False to deactivate.

        Returns:
            str: Confirmation message.
        """
        command = f"cruise_control:{'true' if active else 'false'}"
        return self.send_command(command)
    