
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Dict, List, Optional


class RobotStatus(Enum):
    EN_MARCHE = "en marche"
    EN_PAUSE = "en pause"
    MAINTENANCE = "maintenance"


class RobotType(Enum):
    ASSEMBLEUR = "assembleur"
    PEINTRE = "peintre"
    TRANSPORTEUR = "transporteur"


class TaskType(Enum):
    ASSEMBLER = "Assembler"
    PEINDRE = "Peindre"
    TRANSPORTER = "Transporter"


TASK_TO_ROBOT: Dict[TaskType, RobotType] = {
    TaskType.ASSEMBLER: RobotType.ASSEMBLEUR,
    TaskType.PEINDRE: RobotType.PEINTRE,
    TaskType.TRANSPORTER: RobotType.TRANSPORTEUR,
}


@dataclass
class Task:
    type_tache: TaskType
    description: str

    @property
    def robot_requis(self) -> RobotType:
        return TASK_TO_ROBOT[self.type_tache]


@dataclass
class Robot:
    identifiant: str
    type_robot: RobotType
    statut: RobotStatus = RobotStatus.EN_PAUSE
    tache_en_cours: Optional[Task] = None

    def est_disponible(self) -> bool:
        return (
            self.statut == RobotStatus.EN_MARCHE
            and self.tache_en_cours is None
        )

    def assigner_tache(self, tache: Task) -> None:
        if self.type_robot != tache.robot_requis:
            raise ValueError(
                f"{self.identifiant} ne peut pas effectuer {tache.type_tache.value}"
            )
        if not self.est_disponible():
            raise RuntimeError(f"{self.identifiant} est déjà occupé.")
        self.tache_en_cours = tache

    def terminer_tache(self) -> None:
        self.tache_en_cours = None


class RobotAssembleur(Robot):
    def __init__(self, identifiant: str, statut: RobotStatus = RobotStatus.EN_PAUSE):
        super().__init__(identifiant, RobotType.ASSEMBLEUR, statut)


class RobotPeintre(Robot):
    def __init__(self, identifiant: str, statut: RobotStatus = RobotStatus.EN_PAUSE):
        super().__init__(identifiant, RobotType.PEINTRE, statut)


class RobotTransporteur(Robot):
    def __init__(self, identifiant: str, statut: RobotStatus = RobotStatus.EN_PAUSE):
        super().__init__(identifiant, RobotType.TRANSPORTEUR, statut)


@dataclass
class RobotManager:
    robots: List[Robot] = field(default_factory=list)
    file_d_attente: List[Task] = field(default_factory=list)

    def ajouter_robot(self, robot: Robot) -> None:
        self.robots.append(robot)

    def mettre_a_jour_statut(self, identifiant: str, statut: RobotStatus) -> None:
        robot = self._obtenir_robot(identifiant)
        robot.statut = statut
        if statut != RobotStatus.EN_MARCHE:
            robot.terminer_tache()

    def _obtenir_robot(self, identifiant: str) -> Robot:
        for robot in self.robots:
            if robot.identifiant == identifiant:
                return robot
        raise KeyError(f"Robot {identifiant} introuvable.")

    def robots_par_type(self, type_robot: RobotType) -> List[Robot]:
        return [robot for robot in self.robots if robot.type_robot == type_robot]

    def robots_disponibles(self, type_robot: Optional[RobotType] = None) -> List[Robot]:
        candidats = self.robots
        if type_robot:
            candidats = self.robots_par_type(type_robot)
        return [robot for robot in candidats if robot.est_disponible()]

    def ajouter_tache(self, tache: Task) -> None:
        self.file_d_attente.append(tache)

    def assigner_tache(self, tache: Task) -> bool:
        disponibles = self.robots_disponibles(tache.robot_requis)
        if not disponibles:
            self.ajouter_tache(tache)
            return False
        robot = disponibles[0]
        robot.assigner_tache(tache)
        return True

    def planifier(self) -> None:
        # essaie d'attribuer toutes les tâches en attente
        restantes: List[Task] = []
        for tache in self.file_d_attente:
            if not self.assigner_tache(tache):
                restantes.append(tache)
        self.file_d_attente = restantes

    def terminer_tache(self, identifiant: str) -> None:
        robot = self._obtenir_robot(identifiant)
        robot.terminer_tache()

    def robot_est_occupe(self, identifiant: str) -> bool:
        robot = self._obtenir_robot(identifiant)
        return robot.tache_en_cours is not None

    def rechercher(self, *, type_robot: Optional[RobotType] = None, tache: Optional[TaskType] = None) -> List[Robot]:
        # filtrage combiné sur type et compétence
        resultat = self.robots
        if type_robot:
            resultat = [robot for robot in resultat if robot.type_robot == type_robot]
        if tache:
            type_requis = TASK_TO_ROBOT[tache]
            resultat = [robot for robot in resultat if robot.type_robot == type_requis]
        return resultat

    def etat_robots(self) -> List[str]:
        lignes = []
        for robot in self.robots:
            tache = robot.tache_en_cours.type_tache.value if robot.tache_en_cours else "Aucune"
            lignes.append(
                f"{robot.identifiant} | {robot.type_robot.value} | {robot.statut.value} | Tâche: {tache}"
            )
        return lignes


def demo() -> None:
    manager = RobotManager(
        robots=[
            RobotAssembleur("A-01", RobotStatus.EN_MARCHE),
            RobotPeintre("P-01", RobotStatus.EN_MARCHE),
            RobotTransporteur("T-01", RobotStatus.EN_MARCHE),
            RobotPeintre("P-02", RobotStatus.EN_PAUSE),
        ]
    )

    taches = [
        Task(TaskType.ASSEMBLER, "Assembler le châssis"),
        Task(TaskType.PEINDRE, "Peindre la carrosserie"),
        Task(TaskType.TRANSPORTER, "Déplacer vers la ligne de séchage"),
        Task(TaskType.PEINDRE, "Peindre les portes"),
    ]

    for tache in taches:
        manager.assigner_tache(tache)

    manager.planifier()

    print("Robots disponibles :")
    for ligne in manager.etat_robots():
        print("  ", ligne)

    print("\nRobots peintres :")
    for robot in manager.rechercher(type_robot=RobotType.PEINTRE):
        print("  ", robot.identifiant, "-", robot.statut.value)

    print("\nRobots pouvant peindre :")
    for robot in manager.rechercher(tache=TaskType.PEINDRE):
        print("  ", robot.identifiant)

    print("\nRobot P-01 est occupé ?", manager.robot_est_occupe("P-01"))


if __name__ == "__main__":
    demo()
