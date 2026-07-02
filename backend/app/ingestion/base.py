"""Connecteur de base pour le pipeline d'ingestion — §5.2 de la spécification.

Chaque connecteur suit les 7 étapes du pipeline :
1. Acquisition
2. Détection de delta (hash)
3. Parsing & validation
4. Normalisation
5. Réconciliation des identités
6. Chargement transactionnel
7. Déclenchement aval
"""

import hashlib
import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass, field

from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


@dataclass
class IngestionResult:
    skipped: bool = False
    loaded: int = 0
    errors: list[str] = field(default_factory=list)


class BaseConnector(ABC):
    """Template method pour le pipeline d'ingestion en 7 étapes."""

    def run(self, db: Session) -> IngestionResult:
        """Exécute le pipeline complet."""
        # Étape 1 : Acquisition
        logger.info(f"[{self.name}] Étape 1 : Acquisition")
        raw = self.acquire()
        if raw is None:
            return IngestionResult(errors=["Échec de l'acquisition"])

        # Étape 2 : Détection de delta
        content_hash = hashlib.sha256(raw).hexdigest()
        if self.is_unchanged(content_hash, db):
            logger.info(f"[{self.name}] Aucun changement détecté, skip")
            return IngestionResult(skipped=True)

        # Étape 3 : Parsing & validation de schéma
        logger.info(f"[{self.name}] Étape 3 : Parsing")
        try:
            records = self.parse(raw)
        except Exception as e:
            return IngestionResult(errors=[f"Erreur de parsing : {e}"])

        # Étape 4 : Normalisation
        logger.info(f"[{self.name}] Étape 4 : Normalisation de {len(records)} enregistrements")
        normalized = self.normalize(records)

        # Étape 5 : Réconciliation des identités
        logger.info(f"[{self.name}] Étape 5 : Réconciliation")
        reconciled = self.reconcile(normalized, db)

        # Étape 6 : Chargement transactionnel
        logger.info(f"[{self.name}] Étape 6 : Chargement")
        count = self.load(reconciled, content_hash, db)

        # Étape 7 : Déclenchement aval
        logger.info(f"[{self.name}] Étape 7 : Déclenchement aval")
        self.trigger_downstream(reconciled, db)

        logger.info(f"[{self.name}] Terminé : {count} enregistrements chargés")
        return IngestionResult(loaded=count)

    @property
    @abstractmethod
    def name(self) -> str:
        """Nom du connecteur pour les logs."""
        ...

    @abstractmethod
    def acquire(self) -> bytes | None:
        """Étape 1 : télécharger la ressource source."""
        ...

    def is_unchanged(self, content_hash: str, db: Session) -> bool:
        """Étape 2 : vérifier si le hash a changé. Par défaut, toujours traiter."""
        return False

    @abstractmethod
    def parse(self, raw: bytes) -> list:
        """Étape 3 : parser le contenu brut en records typés."""
        ...

    @abstractmethod
    def normalize(self, records: list) -> list:
        """Étape 4 : mapper vers le modèle interne."""
        ...

    def reconcile(self, records: list, db: Session) -> list:
        """Étape 5 : rattacher les identités. Par défaut, passe-plat."""
        return records

    @abstractmethod
    def load(self, records: list, content_hash: str, db: Session) -> int:
        """Étape 6 : charger en base transactionnellement. Retourne le nombre d'enregistrements."""
        ...

    def trigger_downstream(self, records: list, db: Session) -> None:
        """Étape 7 : déclencher les recalculs aval. Par défaut, rien."""
        pass
