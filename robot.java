package com.miniproj;
public enum EtatRobot { MARCHE, PAUSE, MAINTENANCE }


// TypeTache.java
package com.miniproj;
public enum TypeTache { ASSEMBLER, PEINDRE, TRANSPORTER }


// RobotAssembleur.java
package com.miniproj;
public class RobotAssembleur extends Robot {
public RobotAssembleur(String id){ super(id, "Assembleur"); }
@Override protected boolean isCompatible(Tache t){ return t.getTypeTache() == TypeTache.ASSEMBLER; }
}


// Tache.java
package com.miniproj;
public class Tache {
private String id; private TypeTache typeTache; private int dureeEstimee; private String description;
public Tache(String id, TypeTache typeTache, int duree, String desc){ this.id=id; this.typeTache=typeTache; this.dureeEstimee=duree; this.description=desc; }
public TypeTache getTypeTache(){ return typeTache; }
public String toString(){ return id+"("+typeTache+")"; }
}


// GestionnaireProduction.java
package com.miniproj;
import java.util.*;


public class GestionnaireProduction {
private List<Robot> robots = new ArrayList<>();
private Queue<Tache> fileTaches = new LinkedList<>();


public void ajouterRobot(Robot r){ robots.add(r); }
public void ajouterTache(Tache t){ fileTaches.add(t); }


public void planifier(){
Iterator<Tache> it = fileTaches.iterator();
Queue<Tache> restant = new LinkedList<>();
while(!fileTaches.isEmpty()){
Tache t = fileTaches.poll();
boolean assigned = assigner(t);
if(!assigned) restant.add(t);
}
fileTaches = restant;
}


public boolean assigner(Tache t){
for(Robot r: robots){
if(r.isDisponible() && r.assignerTache(t)) return true;
}
return false;
}


public List<Robot> getRobots(){ return robots; }
}


// Main.java (exécution rapide)
package com.miniproj;


public class Main {
public static void main(String[] args){
GestionnaireProduction g = new GestionnaireProduction();
g.ajouterRobot(new RobotAssembleur("R1"));
g.ajouterRobot(new RobotAssembleur("R2"));
g.ajouterTache(new Tache("T1", TypeTache.ASSEMBLER, 30, "Assembler pièce A"));
g.ajouterTache(new Tache("T2", TypeTache.PEINDRE, 15, "Peindre pièce B"));
g.planifier();
for(Robot r: g.getRobots()) System.out.println(r);
}
}