# Santa Agent on Fabric - carga de datos ficticios en el lakehouse Santa_LH
# Pegar en una celda de un notebook con el lakehouse adjunto y ejecutar (Run)
import random, datetime as dt
import pandas as pd
random.seed(2412)
C = [("Auckland","Nueva Zelanda","Oceanía",13),("Sídney","Australia","Oceanía",11),("Tokio","Japón","Asia",9),("Seúl","Corea del Sur","Asia",9),("Pekín","China","Asia",8),("Manila","Filipinas","Asia",8),("Bangkok","Tailandia","Asia",7),("Bombay","India","Asia",5.5),("Dubái","Emiratos Árabes","Asia",4),("Moscú","Rusia","Europa",3),("Nairobi","Kenia","África",3),("Estambul","Turquía","Europa",3),("El Cairo","Egipto","África",2),("Atenas","Grecia","Europa",2),("Johannesburgo","Sudáfrica","África",2),("Madrid","España","Europa",1),("París","Francia","Europa",1),("Roma","Italia","Europa",1),("Berlín","Alemania","Europa",1),("Lagos","Nigeria","África",1),("Londres","Reino Unido","Europa",0),("Lisboa","Portugal","Europa",0),("Río de Janeiro","Brasil","América",-3),("Buenos Aires","Argentina","América",-3),("Santiago","Chile","América",-3),("Nueva York","Estados Unidos","América",-5),("Bogotá","Colombia","América",-5),("Lima","Perú","América",-5),("Ciudad de México","México","América",-6),("Los Ángeles","Estados Unidos","América",-8)]
ciudades = pd.DataFrame(C, columns=["ciudad","pais","continente","utc_offset"])
ciudades.insert(0,"id_ciudad",range(1,len(C)+1))
ciudades["orden_reparto"] = ciudades["utc_offset"].rank(ascending=False, method="first").astype(int)
G = [("Bicicleta","Deportes",12),("Patinete","Deportes",4),("Balón de fútbol","Deportes",0.5),("Raqueta de tenis","Deportes",0.4),("Muñeca","Juguetes",0.6),("Peluche de oso","Juguetes",0.5),("Tren eléctrico","Juguetes",3),("Coche teledirigido","Juguetes",1.2),("Casa de muñecas","Juguetes",6),("Bloques de construcción","Juguetes",2),("Puzzle 1000 piezas","Juegos",0.9),("Juego de mesa","Juegos",1.5),("Ajedrez","Juegos",1),("Videoconsola","Tecnología",3.2),("Tablet","Tecnología",0.5),("Auriculares","Tecnología",0.3),("Robot programable","Tecnología",1.1),("Cámara instantánea","Tecnología",0.6),("Libro de aventuras","Libros",0.4),("Cómic","Libros",0.2),("Enciclopedia infantil","Libros",2),("Kit de pintura","Arte",0.8),("Guitarra","Música",2.5),("Teclado musical","Música",4),("Kit de ciencia","Ciencia",1.6),("Telescopio","Ciencia",3.5),("Microscopio","Ciencia",1.8),("Disfraz de superhéroe","Ropa",0.4),("Bufanda de lana","Ropa",0.2),("Zapatillas","Ropa",0.9)]
E = ["Elfo Twinkle","Elfa Pippa","Elfo Jingle","Elfa Nieves","Elfo Buddy"]
regalos = pd.DataFrame(G, columns=["regalo","categoria","peso_kg"])
regalos.insert(0,"id_regalo",range(1,len(G)+1))
regalos["elfo_responsable"] = [E[i%5] for i in range(len(G))]
N = ["Lucía","Hugo","Sofía","Martín","Martina","Lucas","Valeria","Mateo","Emma","Leo","Olivia","Daniel","Aitana","Pablo","Julia","Álex","Noa","Manuel","Carla","Enzo","Mía","Adrián","Sara","Bruno","Alba","Marco","Vega","Thiago","Lola","Iker","Amaia","Nico","Chloe","Kenji","Yuna","Arjun","Amara","Liam","Zoe","Omar"]
K = []
for i in range(1,1501):
    p = random.randint(5,100)
    K.append((i, random.choice(N), random.randint(3,12), random.randint(1,len(C)), p, "Bueno" if p>=40 else "Travieso"))
ninos = pd.DataFrame(K, columns=["id_nino","nombre","edad","id_ciudad","puntos_bondad","comportamiento"])
L = []; j = 1
for n in K:
    for pr in range(1, random.randint(1,3)+1):
        L.append((j, n[0], random.randint(1,len(G)), pr, dt.date(2026,11,random.randint(1,26)))); j += 1
cartas = pd.DataFrame(L, columns=["id_carta","id_nino","id_regalo","prioridad","fecha_carta"])
dem = cartas[cartas.prioridad==1].merge(ninos[ninos.comportamiento=="Bueno"], on="id_nino").groupby("id_regalo").size()
regalos["stock"] = [int(dem.get(r,0)*random.uniform(0.85,1.3)) for r in regalos.id_regalo]
R = [("Rudolph","Cabeza",250,"Listo"),("Dasher","Delantero izquierdo",200,"Listo"),("Dancer","Delantero derecho",200,"Listo"),("Prancer","Centro izquierdo",220,"Listo"),("Vixen","Centro derecho",220,"Resfriado leve"),("Comet","Trasero izquierdo",240,"Listo"),("Cupid","Trasero derecho",240,"Listo"),("Donner","Trasero centro",260,"Listo"),("Blitzen","Reserva",230,"Listo")]
renos = pd.DataFrame(R, columns=["nombre","posicion","capacidad_kg","estado"])
renos.insert(0,"id_reno",range(1,len(R)+1))
P = cartas[cartas.prioridad==1].merge(ninos, on="id_nino").merge(ciudades[["id_ciudad","utc_offset"]], on="id_ciudad")
T = []
for k,r in enumerate(P.itertuples(), 1):
    prev = dt.datetime(2026,12,25,0,0) - dt.timedelta(hours=r.utc_offset) + dt.timedelta(minutes=random.randint(0,59))
    est = random.choices(["Entregado","Pendiente","Reprogramado"],[60,32,8])[0]
    inc = random.choice(["Chimenea demasiado estrecha","Perro despierto","Niño despierto","Niebla densa","Dirección incorrecta"]) if est=="Reprogramado" else None
    T.append((k, r.id_carta, r.id_nino, r.id_ciudad, r.id_regalo, "Regalo" if r.comportamiento=="Bueno" else "Carbón", prev, prev+dt.timedelta(minutes=random.randint(0,20)) if est=="Entregado" else None, est, inc))
entregas = pd.DataFrame(T, columns=["id_entrega","id_carta","id_nino","id_ciudad","id_regalo_pedido","tipo","hora_prevista_utc","hora_entrega_utc","estado","incidencia"])
tablas = {"ciudades":ciudades,"ninos":ninos,"regalos":regalos,"cartas":cartas,"renos":renos,"entregas":entregas}
try:
    for n,d in tablas.items():
        spark.createDataFrame(d).write.mode("overwrite").option("overwriteSchema","true").saveAsTable(n)
        print(n, len(d))
except NameError:
    for n,d in tablas.items(): print(n, len(d), list(d.columns))
