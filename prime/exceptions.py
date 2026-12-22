"""Exceptions personnalisées de la bibliothèque."""


class ErreurJournal(Exception):
    """Classe de base de toutes les erreurs de la bibliothèque."""


class NomInvalideErreur(ErreurJournal):
    """Levée lorsque le nom d'une entrée est vide ou n'est pas un texte."""


class CategorieInvalideErreur(ErreurJournal):
    """Levée lorsqu'une collection reçoit une catégorie inconnue."""


class CollectionIntrouvableErreur(ErreurJournal):
    """Levée lorsqu'aucune collection ne correspond à l'identifiant."""


class SauvegardeErreur(ErreurJournal):
    """Levée lorsqu'une sauvegarde est impossible à écrire ou à relire."""


class DateInvalideErreur(ErreurJournal):
    """Levée lorsqu'une date ou une heure est incorrecte."""


class TransitionInterditeErreur(ErreurJournal):
    """Levée lorsqu'un changement d'état n'est pas autorisé."""


class EntreeIntrouvableErreur(ErreurJournal):
    """Levée lorsqu'aucune entrée ne correspond à l'identifiant demandé."""


class HumeurInvalideErreur(ErreurJournal):
    """Levée lorsqu'une humeur n'est pas un entier de 1 à 5."""


class RechercheInvalideErreur(ErreurJournal):
    """Levée lorsqu'un critère de recherche est incorrect."""
