from threading import Lock


class DataManager:

    def __init__(self):

        # Latest reading for every transformer
        self.latest_telemetry = {}

        # Historical live readings
        self.telemetry_history = []

        # Thread safety
        self.lock = Lock()


    # =====================================================
    # UPDATE TRANSFORMER
    # =====================================================

    def update_transformer(self, transformer_id, telemetry):

        with self.lock:

            # Store latest reading
            self.latest_telemetry[transformer_id] = telemetry

            # Add transformer ID to the record
            history_record = telemetry.copy()

            history_record["transformer_id"] = transformer_id

            # Store in history
            self.telemetry_history.append(
                history_record
            )


    # =====================================================
    # GET ONE TRANSFORMER
    # =====================================================

    def get_transformer(self, transformer_id):

        with self.lock:

            return self.latest_telemetry.get(
                transformer_id
            )


    # =====================================================
    # GET ALL TRANSFORMERS
    # =====================================================

    def get_all_transformers(self):

        with self.lock:

            return self.latest_telemetry.copy()


    # =====================================================
    # GET HISTORY
    # =====================================================

    def get_history(self, transformer_id=None):

        with self.lock:

            if transformer_id is None:

                return self.telemetry_history.copy()


            return [

                record

                for record in self.telemetry_history

                if record["transformer_id"] == transformer_id

            ]


    # =====================================================
    # GET COUNT
    # =====================================================

    def get_transformer_count(self):

        with self.lock:

            return len(
                self.latest_telemetry
            )


    # =====================================================
    # CLEAR
    # =====================================================

    def clear(self):

        with self.lock:

            self.latest_telemetry.clear()

            self.telemetry_history.clear()