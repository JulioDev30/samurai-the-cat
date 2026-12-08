from datetime import datetime
import os
import pickle

class SaveLoadSystem:
    def __init__(self, file_extension=".pkl", save_folder="saves"):
        self.file_extension = (
            file_extension if file_extension.startswith(".") else f".{file_extension}"
        )
        self.save_folder = save_folder
        os.makedirs(self.save_folder, exist_ok=True)

    def _caminho_slot(self, slot: int) -> str:
        return os.path.join(self.save_folder, f"slot_{slot}{self.file_extension}")

    def _caminho_config(self) -> str:
        return os.path.join(self.save_folder, f"config{self.file_extension}")

    def salvar_config(self, controles: dict | None = None, audio: dict | None = None):
        dados = self.carregar_config() or {}
        if not isinstance(dados, dict):
            dados = {}

        if controles is not None:
            dados["controles"] = dict(controles)
        if audio is not None:
            dados["audio"] = {
                "mestre": float(audio.get("mestre", 1.0)),
                "musica": float(audio.get("musica", 0.2)),
                "sfx": float(audio.get("sfx", 0.8)),
            }

        dados["salvo_em"] = datetime.now().strftime("%d/%m/%Y %H:%M")
        with open(self._caminho_config(), "wb") as arquivo:
            pickle.dump(dados, arquivo)

    def carregar_config(self) -> dict | None:
        caminho = self._caminho_config()
        if not os.path.exists(caminho):
            return None
        try:
            with open(caminho, "rb") as arquivo:
                return pickle.load(arquivo)
        except (OSError, pickle.PickleError, EOFError):
            return None

    def existe_slot(self, slot: int) -> bool:
        return os.path.exists(self._caminho_slot(slot))

    def salvar_slot(self, slot: int, payload: dict):
        payload = dict(payload)
        payload["salvo_em"] = datetime.now().strftime("%d/%m/%Y %H:%M")
        caminho = self._caminho_slot(slot)
        with open(caminho, "wb") as arquivo:
            pickle.dump(payload, arquivo)

    def carregar_slot(self, slot: int) -> dict | None:
        if not self.existe_slot(slot):
            return None
        caminho = self._caminho_slot(slot)
        with open(caminho, "rb") as arquivo:
            return pickle.load(arquivo)

    def apagar_slot(self, slot: int):
        caminho = self._caminho_slot(slot)
        if os.path.exists(caminho):
            os.remove(caminho)

    def listar_slots(self, total_slots: int = 3) -> list[dict]:
        resumo = []
        for slot in range(1, total_slots + 1):
            dados = self.carregar_slot(slot)
            resumo.append({
                "slot": slot,
                "ocupado": dados is not None,
                "dados": dados,
            })
        return resumo