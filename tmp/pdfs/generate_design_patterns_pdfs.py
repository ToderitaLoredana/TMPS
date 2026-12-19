from __future__ import annotations

import os
import re
from dataclasses import dataclass
from typing import List, Tuple

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Flowable, Frame, KeepTogether, PageBreak, PageTemplate,
    Paragraph, Preformatted, Spacer, Table, TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents


ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
OUT = os.path.join(ROOT, "output", "pdf")
os.makedirs(OUT, exist_ok=True)

pdfmetrics.registerFont(TTFont("Arial", "/System/Library/Fonts/Supplemental/Arial.ttf"))
pdfmetrics.registerFont(TTFont("Arial-Bold", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"))
pdfmetrics.registerFont(TTFont("Arial-Italic", "/System/Library/Fonts/Supplemental/Arial Italic.ttf"))

PAGE_W, PAGE_H = A4
NAVY = colors.HexColor("#11263D")
BLUE = colors.HexColor("#1D6FA5")
CYAN = colors.HexColor("#36B6C9")
INK = colors.HexColor("#19232D")
MUTED = colors.HexColor("#607080")
PALE = colors.HexColor("#EEF5F8")
CREAM = colors.HexColor("#FAF7F0")
GREEN = colors.HexColor("#2B8A6E")
RED = colors.HexColor("#B34A4A")


@dataclass
class Entry:
    group: str
    name: str
    ro_title: str
    ro_definition: str
    en_definition: str
    ro_purpose: str
    en_purpose: str
    ro_problem: str
    en_problem: str
    ro_real: str
    en_real: str
    ro_when: List[str]
    en_when: List[str]
    ro_avoid: List[str]
    en_avoid: List[str]
    nodes: List[str]
    edges: List[Tuple[int, int, str]]
    code: str
    ro_walk: str
    en_walk: str


def E(group, name, ro_title, ro_definition, en_definition, ro_purpose, en_purpose,
      ro_problem, en_problem, ro_real, en_real, ro_when, en_when, ro_avoid,
      en_avoid, nodes, edges, code, ro_walk, en_walk):
    return Entry(group, name, ro_title, ro_definition, en_definition, ro_purpose,
                 en_purpose, ro_problem, en_problem, ro_real, en_real, ro_when,
                 en_when, ro_avoid, en_avoid, nodes, edges, code.strip(), ro_walk,
                 en_walk)


ENTRIES = [
E("Creational", "Abstract Factory", "Abstract Factory (Fabrică abstractă)",
"Oferă o interfață pentru crearea unor familii de obiecte înrudite, fără a preciza clasele lor concrete.",
"Provides an interface for creating families of related objects without naming their concrete classes.",
"Separă alegerea unei familii de produse de codul care folosește produsele și garantează compatibilitatea lor.",
"Separates selection of a product family from the code that consumes it and keeps family members compatible.",
"Codul client ajunge să conțină condiții pentru fiecare platformă sau temă și poate combina accidental produse incompatibile.",
"Client code accumulates platform or theme conditionals and can accidentally mix incompatible products.",
"Un magazin de mobilă oferă seturi complete în stil modern sau victorian; piesele din același set sunt proiectate să se potrivească.",
"A furniture store offers complete modern or Victorian sets; pieces from one set are designed to match.",
["Există mai multe familii de produse care trebuie schimbate împreună.", "Clientul nu trebuie să cunoască implementările concrete.", "Compatibilitatea dintre produse este o regulă importantă."],
["Several product families must be switched together.", "Clients should not know concrete implementations.", "Compatibility among products is an important invariant."],
["Există un singur produs simplu.", "Familiile se schimbă foarte des ca structură; adăugarea unui nou tip de produs afectează toate fabricile."],
["There is only one simple product.", "The family shape changes often; adding a product type touches every factory."],
["GUIFactory\ncreate_button()\ncreate_checkbox()", "WinFactory", "MacFactory", "Button", "Checkbox"],
[(1,0,"implements"),(2,0,"implements"),(0,3,"creates"),(0,4,"creates")],
'''from abc import ABC, abstractmethod

class Button(ABC):
    @abstractmethod
    def render(self) -> str: ...

class Checkbox(ABC):
    @abstractmethod
    def render(self) -> str: ...

class WinButton(Button):
    def render(self): return "Windows button"

class MacButton(Button):
    def render(self): return "macOS button"

class WinCheckbox(Checkbox):
    def render(self): return "Windows checkbox"

class MacCheckbox(Checkbox):
    def render(self): return "macOS checkbox"

class GUIFactory(ABC):
    @abstractmethod
    def create_button(self) -> Button: ...
    @abstractmethod
    def create_checkbox(self) -> Checkbox: ...

class WinFactory(GUIFactory):
    def create_button(self): return WinButton()
    def create_checkbox(self): return WinCheckbox()

class MacFactory(GUIFactory):
    def create_button(self): return MacButton()
    def create_checkbox(self): return MacCheckbox()

def build_screen(factory: GUIFactory):
    return [factory.create_button().render(),
            factory.create_checkbox().render()]

print(build_screen(MacFactory()))''',
"Clientul primește o fabrică, nu clase concrete. Schimbarea platformei înseamnă injectarea altei fabrici; produsele rămân din aceeași familie.",
"The client receives a factory, not concrete classes. Switching platform means injecting another factory; products remain in one family."),

E("Creational", "Builder", "Builder (Constructor)",
"Separă construirea pas cu pas a unui obiect complex de reprezentarea sa finală.",
"Separates the step-by-step construction of a complex object from its final representation.",
"Face explicit procesul de asamblare și permite reutilizarea acelorași pași pentru rezultate diferite.",
"Makes the assembly process explicit and reuses the same steps for different results.",
"Constructorii cu mulți parametri devin greu de citit, iar unele configurații intermediare pot fi invalide.",
"Constructors with many parameters become unreadable, and some intermediate configurations may be invalid.",
"Un meniu este construit alegând felul principal, garnitura, băutura și desertul; directorul poate impune ordinea.",
"A meal is assembled by choosing a main dish, side, drink, and dessert; a director can enforce the order.",
["Obiectul are mulți parametri opționali.", "Construcția trebuie validată sau executată în pași.", "Aceeași rețetă produce reprezentări diferite."],
["The object has many optional parameters.", "Construction needs validation or ordered steps.", "The same recipe should produce different representations."],
["Obiectul este mic și are un constructor clar.", "Builder-ul ar adăuga mai multe clase decât valoare."],
["The object is small with a clear constructor.", "The builder would add more classes than value."],
["Director", "ReportBuilder", "PDFReportBuilder", "Report"],
[(0,1,"orchestrates"),(2,1,"implements"),(1,3,"builds")],
'''from dataclasses import dataclass, field

@dataclass(frozen=True)
class Report:
    title: str
    sections: tuple[str, ...]
    footer: str = ""

class ReportBuilder:
    def __init__(self): self.reset()
    def reset(self):
        self._title = "Untitled"
        self._sections = []
        self._footer = ""
        return self
    def title(self, value):
        self._title = value; return self
    def add_section(self, value):
        self._sections.append(value); return self
    def footer(self, value):
        self._footer = value; return self
    def build(self):
        if not self._sections:
            raise ValueError("At least one section is required")
        return Report(self._title, tuple(self._sections), self._footer)

report = (ReportBuilder()
          .title("Quarterly Results")
          .add_section("Revenue: +12%")
          .add_section("Retention: 94%")
          .footer("Internal")
          .build())
print(report)''',
"Metodele fluent returnează builder-ul. build() validează rezultatul și livrează un obiect imuabil, reducând riscul unei configurații parțiale.",
"Fluent methods return the builder. build() validates the result and emits an immutable object, reducing partial-configuration risk."),

E("Creational", "Factory Method", "Factory Method (Metodă fabrică)",
"Definește o metodă de creare, lăsând subclaselor sau implementărilor decizia asupra clasei concrete instanțiate.",
"Defines a creation method while letting subclasses or implementations decide which concrete class to instantiate.",
"Mută variația de creare într-un punct extensibil, astfel încât algoritmul principal să lucreze cu o abstracție.",
"Moves creation variation into an extensible point so the main algorithm works with an abstraction.",
"O clasă cunoaște prea multe implementări și trebuie modificată de fiecare dată când apare un produs nou.",
"A class knows too many implementations and must change whenever a new product appears.",
"O companie de logistică procesează la fel expedierea, dar creează un camion sau o navă în funcție de filială.",
"A logistics company processes delivery the same way but creates a truck or ship depending on the branch.",
["Clasa exactă nu este cunoscută până la rulare.", "Un framework oferă fluxul, iar extensiile aleg produsul.", "Vrei să izolezi new/constructorul de logica de business."],
["The exact class is unknown until runtime.", "A framework owns the flow while extensions choose the product.", "You want to isolate construction from business logic."],
["O funcție simplă cu două ramuri este suficientă.", "Nu există o abstracție stabilă pentru produs."],
["A simple two-branch function is enough.", "There is no stable product abstraction."],
["Logistics\nplan_delivery()\ncreate_transport()", "RoadLogistics", "SeaLogistics", "Transport\ndeliver()"],
[(1,0,"extends"),(2,0,"extends"),(0,3,"creates")],
'''from abc import ABC, abstractmethod

class Transport(ABC):
    @abstractmethod
    def deliver(self, cargo: str) -> str: ...

class Truck(Transport):
    def deliver(self, cargo): return f"Road delivery: {cargo}"

class Ship(Transport):
    def deliver(self, cargo): return f"Sea delivery: {cargo}"

class Logistics(ABC):
    @abstractmethod
    def create_transport(self) -> Transport: ...
    def plan_delivery(self, cargo: str) -> str:
        vehicle = self.create_transport()
        return vehicle.deliver(cargo)

class RoadLogistics(Logistics):
    def create_transport(self): return Truck()

class SeaLogistics(Logistics):
    def create_transport(self): return Ship()

print(RoadLogistics().plan_delivery("books"))''',
"plan_delivery() păstrează algoritmul comun, iar create_transport() este punctul de extensie. Subclasele schimbă produsul fără a duplica fluxul.",
"plan_delivery() keeps the common algorithm, while create_transport() is the extension point. Subclasses change the product without duplicating the flow."),

E("Creational", "Prototype", "Prototype (Prototip)",
"Creează obiecte noi prin copierea unui exemplar existent, numit prototip.",
"Creates new objects by copying an existing instance called a prototype.",
"Evită reconstrucția costisitoare și permite clonarea configurațiilor cunoscute la rulare.",
"Avoids expensive reconstruction and enables cloning configurations discovered at runtime.",
"Crearea unui obiect necesită configurare complexă sau date costisitoare, iar clientul nu ar trebui să depindă de clasa concretă.",
"Creating an object requires complex setup or expensive data, and the client should not depend on its concrete class.",
"Un arhitect copiază planul unei case deja configurate și modifică doar finisajele pentru noul client.",
"An architect copies an already configured house plan and changes only the finishes for a new client.",
["Inițializarea este scumpă.", "Configurațiile de bază sunt mai importante decât clasele.", "Ai nevoie de copii independente ale unei structuri compuse."],
["Initialization is expensive.", "Base configurations matter more than classes.", "You need independent copies of a composed structure."],
["Identitatea unică nu poate fi copiată.", "Obiectul conține resurse externe greu de duplicat, precum socket-uri."],
["Unique identity must not be copied.", "The object owns external resources that cannot be duplicated safely, such as sockets."],
["Prototype\nclone()", "ConfiguredDocument", "Client"],
[(1,0,"implements"),(2,0,"clone()")],
'''from dataclasses import dataclass, field
from copy import deepcopy

@dataclass
class Document:
    title: str
    styles: dict[str, str] = field(default_factory=dict)
    sections: list[str] = field(default_factory=list)

    def clone(self, **changes):
        copy = deepcopy(self)
        for name, value in changes.items():
            setattr(copy, name, value)
        return copy

template = Document(
    "Invoice template",
    styles={"font": "Arial", "color": "navy"},
    sections=["Customer", "Items", "Total"],
)
invoice = template.clone(title="Invoice #1042")
invoice.sections.append("Payment terms")

print(template.sections)  # unchanged
print(invoice.sections)''',
"deepcopy() este important deoarece dicționarele și listele trebuie să devină independente. Parametrii changes permit personalizarea copiei într-un singur pas.",
"deepcopy() matters because dictionaries and lists must become independent. The changes parameters customize the copy in one step."),

E("Creational", "Singleton", "Singleton (Instanță unică)",
"Restricționează o clasă la o singură instanță și oferă un punct global de acces la ea.",
"Restricts a class to one instance and provides a global access point to it.",
"Coordonează accesul la o resursă care trebuie să existe o singură dată într-un proces.",
"Coordinates access to a resource that must exist only once within a process.",
"Mai multe instanțe ale unui registru sau manager ar produce stare divergentă ori conflicte asupra aceleiași resurse.",
"Multiple instances of a registry or manager would create divergent state or conflicts over the same resource.",
"Într-o clădire există un singur panou central de control al alarmei, accesat din mai multe zone.",
"A building has one central alarm control panel accessed from several areas.",
["Unicitatea este o cerință reală a domeniului.", "Ciclul de viață trebuie controlat central.", "Poți testa și reseta explicit starea."],
["Uniqueness is a real domain requirement.", "Lifecycle must be centrally controlled.", "State can be explicitly tested and reset."],
["Este folosit doar ca scurtătură pentru variabile globale.", "Ai nevoie de instanțe izolate în teste sau de scalare între procese."],
["It is merely a shortcut for global variables.", "You need isolated test instances or scaling across processes."],
["Singleton\n_instance\n__new__()", "Client A", "Client B"],
[(1,0,"gets same"),(2,0,"gets same")],
'''from threading import Lock

class Settings:
    _instance = None
    _lock = Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    obj = super().__new__(cls)
                    obj.values = {}
                    cls._instance = obj
        return cls._instance

first = Settings()
second = Settings()
first.values["theme"] = "dark"

assert first is second
print(second.values["theme"])

# Prefer dependency injection when uniqueness is not essential.''',
"__new__ controlează alocarea, iar blocarea protejează prima creare concurentă. Comentariul final este esențial: Singleton trebuie folosit rar și intenționat.",
"__new__ controls allocation, and the lock protects concurrent first creation. The final comment is essential: use Singleton rarely and deliberately."),

E("Structural", "Adapter", "Adapter (Adaptor)",
"Convertește interfața unei clase existente în interfața așteptată de client.",
"Converts an existing class interface into the interface expected by the client.",
"Permite colaborarea componentelor incompatibile fără modificarea lor internă.",
"Allows incompatible components to collaborate without modifying their internals.",
"O bibliotecă veche sau externă oferă operațiile potrivite, dar cu nume, tipuri sau protocol diferit.",
"A legacy or external library provides the right capability through different names, types, or protocol.",
"Un adaptor de priză face compatibile forma fișei și standardul local, fără să schimbe aparatul.",
"A power-plug adapter bridges the appliance plug and local socket without changing the appliance.",
["Integrezi API-uri externe sau legacy.", "Vrei să păstrezi interfața internă stabilă.", "Conversia este locală și clară."],
["You integrate third-party or legacy APIs.", "You want to keep the internal interface stable.", "The conversion is local and explicit."],
["Poți modifica direct ambele componente.", "Adaptorul ar ascunde diferențe semantice importante."],
["You can directly modify both components.", "The adapter would hide important semantic differences."],
["Client", "PaymentProcessor\npay(amount)", "LegacyGateway\nmake_charge(cents)", "GatewayAdapter"],
[(0,1,"uses"),(3,1,"implements"),(3,2,"wraps")],
'''from abc import ABC, abstractmethod

class PaymentProcessor(ABC):
    @abstractmethod
    def pay(self, amount: float) -> str: ...

class LegacyGateway:
    def make_charge(self, cents: int) -> str:
        return f"charged {cents} cents"

class GatewayAdapter(PaymentProcessor):
    def __init__(self, gateway: LegacyGateway):
        self.gateway = gateway
    def pay(self, amount: float) -> str:
        cents = round(amount * 100)
        return self.gateway.make_charge(cents)

def checkout(processor: PaymentProcessor):
    return processor.pay(19.95)

print(checkout(GatewayAdapter(LegacyGateway())))''',
"Adaptorul traduce atât numele metodei, cât și unitatea monetară. checkout() rămâne independent de detaliile furnizorului vechi.",
"The adapter translates both the method name and monetary unit. checkout() stays independent of legacy-provider details."),

E("Structural", "Bridge", "Bridge (Punte)",
"Separă o abstracție de implementarea ei, astfel încât ambele ierarhii să poată evolua independent.",
"Separates an abstraction from its implementation so both hierarchies can evolve independently.",
"Înlocuiește explozia de subclase rezultată din combinarea a două dimensiuni de variație.",
"Replaces the subclass explosion caused by combining two independent dimensions of variation.",
"Combinarea tipurilor de telecomandă cu tipurile de dispozitiv ar necesita o clasă pentru fiecare pereche.",
"Combining remote-control types with device types would require one class for every pair.",
"O telecomandă poate controla televizoare de mărci diferite; telecomanda și aparatul evoluează separat.",
"A remote control can operate different television brands; remote and device evolve separately.",
["Ai două axe independente de schimbare.", "Vrei să alegi implementarea la rulare.", "Moștenirea produce prea multe combinații."],
["You have two independent axes of change.", "You want to select implementation at runtime.", "Inheritance creates too many combinations."],
["Există o singură dimensiune stabilă.", "Indirecția suplimentară nu aduce extensibilitate reală."],
["There is one stable dimension.", "The extra indirection brings no real extensibility."],
["Remote\ndevice", "AdvancedRemote", "Device", "TV", "Radio"],
[(1,0,"extends"),(0,2,"has"),(3,2,"implements"),(4,2,"implements")],
'''from abc import ABC, abstractmethod

class Device(ABC):
    @abstractmethod
    def enable(self): ...
    @abstractmethod
    def disable(self): ...
    @abstractmethod
    def set_volume(self, value: int): ...

class TV(Device):
    def __init__(self): self.on, self.volume = False, 20
    def enable(self): self.on = True
    def disable(self): self.on = False
    def set_volume(self, value): self.volume = max(0, min(100, value))

class Remote:
    def __init__(self, device: Device): self.device = device
    def power_on(self): self.device.enable()

class AdvancedRemote(Remote):
    def mute(self): self.device.set_volume(0)

tv = TV()
remote = AdvancedRemote(tv)
remote.power_on(); remote.mute()
print(tv.on, tv.volume)''',
"Remote este abstracția, Device este implementarea. Orice telecomandă poate fi combinată cu orice dispozitiv care respectă contractul.",
"Remote is the abstraction and Device the implementation. Any remote can be combined with any device that honors the contract."),

E("Structural", "Composite", "Composite (Compozit)",
"Compune obiecte într-o structură arborescentă și tratează uniform obiectele individuale și grupurile.",
"Composes objects into a tree and treats individual objects and groups uniformly.",
"Permite algoritmilor să traverseze și să opereze asupra unei ierarhii fără ramuri speciale pentru frunze și containere.",
"Lets algorithms traverse and operate on a hierarchy without special branches for leaves and containers.",
"Clientul trebuie să calculeze recursiv valori pentru fișiere și directoare, produse și cutii sau controale UI.",
"The client must recursively compute values for files and folders, products and boxes, or UI controls.",
"Un director conține fișiere și alte directoare; dimensiunea totală se calculează prin aceeași operație size().",
"A folder contains files and other folders; total size is computed through the same size() operation.",
["Domeniul este natural un arbore parte-întreg.", "Frunzele și grupurile au operații comune.", "Operațiile recursive trebuie centralizate."],
["The domain naturally forms a part-whole tree.", "Leaves and groups share operations.", "Recursive operations should be centralized."],
["Ierarhia nu este arborescentă.", "Frunzele și containerele nu au un contract semantic comun."],
["The structure is not a tree.", "Leaves and containers do not share a meaningful contract."],
["Component\nsize()", "File", "Folder\nchildren[]", "Client"],
[(1,0,"implements"),(2,0,"implements"),(2,0,"contains"),(3,0,"uses")],
'''from abc import ABC, abstractmethod

class Node(ABC):
    @abstractmethod
    def size(self) -> int: ...

class File(Node):
    def __init__(self, name, bytes_): self.name, self.bytes = name, bytes_
    def size(self): return self.bytes

class Folder(Node):
    def __init__(self, name): self.name, self.children = name, []
    def add(self, *nodes: Node): self.children.extend(nodes)
    def size(self): return sum(child.size() for child in self.children)

root = Folder("project")
src = Folder("src")
src.add(File("app.py", 1200), File("model.py", 800))
root.add(src, File("README.md", 300))
print(root.size())  # 2300''',
"File și Folder expun aceeași operație. Folder deleagă recursiv către copii, iar clientul nu verifică tipul fiecărui nod.",
"File and Folder expose the same operation. Folder delegates recursively to children, and the client never checks node types."),

E("Structural", "Decorator", "Decorator (Decorator)",
"Atașează dinamic responsabilități unui obiect prin învelirea lui într-un obiect cu aceeași interfață.",
"Dynamically attaches responsibilities to an object by wrapping it in another object with the same interface.",
"Combină funcționalități flexibil, fără o subclasă pentru fiecare combinație.",
"Combines behaviors flexibly without a subclass for every possible combination.",
"Moștenirea produce combinații precum cafea-cu-lapte-cu-caramel, iar ordinea funcționalităților devine rigidă.",
"Inheritance produces combinations such as coffee-with-milk-with-caramel, and behavior order becomes rigid.",
"O băutură de bază primește opțional lapte, sirop și frișcă, fiecare adăugând cost și descriere.",
"A base drink optionally receives milk, syrup, and cream, each adding cost and description.",
["Funcționalitățile trebuie combinate la rulare.", "Interfața poate rămâne identică.", "Vrei să respecți Open/Closed."],
["Behaviors must be combined at runtime.", "The interface can stay identical.", "You want to follow Open/Closed."],
["Ordinea wrapperelor ar deveni greu de înțeles.", "O configurație explicită de date ar fi mai simplă."],
["Wrapper order would become hard to understand.", "An explicit data configuration would be simpler."],
["Beverage\ncost()\ndescription()", "Coffee", "Decorator\nwrapped", "Milk", "Caramel"],
[(1,0,"implements"),(2,0,"implements"),(2,0,"wraps"),(3,2,"extends"),(4,2,"extends")],
'''from abc import ABC, abstractmethod

class Beverage(ABC):
    @abstractmethod
    def cost(self) -> float: ...
    @abstractmethod
    def description(self) -> str: ...

class Coffee(Beverage):
    def cost(self): return 2.0
    def description(self): return "coffee"

class AddOn(Beverage):
    def __init__(self, wrapped: Beverage): self.wrapped = wrapped

class Milk(AddOn):
    def cost(self): return self.wrapped.cost() + 0.5
    def description(self): return self.wrapped.description() + ", milk"

class Caramel(AddOn):
    def cost(self): return self.wrapped.cost() + 0.7
    def description(self): return self.wrapped.description() + ", caramel"

drink = Caramel(Milk(Coffee()))
print(drink.description(), drink.cost())''',
"Fiecare decorator păstrează contractul Beverage și deleagă către obiectul învelit înainte de a adăuga comportamentul propriu.",
"Each decorator preserves the Beverage contract and delegates to the wrapped object before adding its own behavior."),

E("Structural", "Facade", "Facade (Fațadă)",
"Oferă o interfață simplificată și unificată către un subsistem complex.",
"Provides a simplified, unified interface to a complex subsystem.",
"Reduce cuplarea clientului la numeroase clase și ordonează un flux uzual într-un singur punct.",
"Reduces client coupling to many classes and coordinates a common workflow in one place.",
"Pentru o operație obișnuită, clientul trebuie să cunoască ordinea exactă a mai multor servicii și detalii interne.",
"For a common operation, the client must know the exact order of several services and internal details.",
"Recepția unui hotel coordonează rezervarea, plata și cheia camerei printr-un singur punct de contact.",
"A hotel front desk coordinates booking, payment, and room key through one contact point.",
["Există un flux frecvent peste un subsistem complex.", "Vrei o graniță clară între straturi.", "Clienții nu au nevoie de toate opțiunile avansate."],
["A frequent workflow crosses a complex subsystem.", "You want a clear boundary between layers.", "Clients do not need every advanced option."],
["Fațada ar deveni un obiect gigantic cu toată logica.", "Clientul are nevoie legitimă de API-ul granular."],
["The facade would become a giant object containing all logic.", "The client legitimately needs the granular API."],
["OrderFacade\nplace_order()", "Inventory", "Payment", "Shipping", "Client"],
[(4,0,"uses"),(0,1,"calls"),(0,2,"calls"),(0,3,"calls")],
'''class Inventory:
    def reserve(self, sku, qty): return f"reserved {qty} x {sku}"

class Payment:
    def charge(self, customer, amount): return f"charged {customer}: {amount}"

class Shipping:
    def schedule(self, sku, qty): return f"shipping {qty} x {sku}"

class OrderFacade:
    def __init__(self):
        self.inventory = Inventory()
        self.payment = Payment()
        self.shipping = Shipping()

    def place_order(self, customer, sku, qty, amount):
        steps = [
            self.inventory.reserve(sku, qty),
            self.payment.charge(customer, amount),
            self.shipping.schedule(sku, qty),
        ]
        return " | ".join(steps)

print(OrderFacade().place_order("Ana", "BOOK", 2, 30))''',
"Clientul apelează un singur caz de utilizare. Clasele subsistemului rămân disponibile pentru scenarii avansate, dar fluxul standard este centralizat.",
"The client calls one use case. Subsystem classes remain available for advanced scenarios, while the standard flow is centralized."),

E("Structural", "Flyweight", "Flyweight (Obiect partajat)",
"Partajează starea intrinsecă neschimbătoare între multe obiecte mici și păstrează starea extrinsecă în afara lor.",
"Shares immutable intrinsic state among many small objects while keeping extrinsic state outside them.",
"Reduce consumul de memorie când un număr foarte mare de obiecte repetă aceleași date.",
"Reduces memory usage when a very large number of objects repeat the same data.",
"Milioane de elemente grafice stochează aceeași textură, culoare sau configurație, multiplicând inutil memoria.",
"Millions of graphical elements store the same texture, color, or configuration, wasting memory.",
"Într-o pădure, mii de copaci împart specia și textura, dar au poziții diferite.",
"In a forest, thousands of trees share species and texture but have different positions.",
["Numărul de obiecte este foarte mare și memoria este măsurată.", "Starea partajată este imuabilă.", "Starea specifică poate fi transmisă la apel."],
["The object count is huge and memory has been measured.", "Shared state is immutable.", "Instance-specific state can be supplied at call time."],
["Nu există presiune reală asupra memoriei.", "Starea partajată este mutabilă și ar produce interferențe."],
["There is no measured memory pressure.", "Shared state is mutable and would cause interference."],
["FlyweightFactory", "TreeType\nname\ncolor", "Tree\nx,y,type", "Forest"],
[(0,1,"caches"),(2,1,"shares"),(3,2,"owns many")],
'''from dataclasses import dataclass

@dataclass(frozen=True)
class TreeType:
    species: str
    color: str
    texture: str

class TreeTypeFactory:
    _cache: dict[tuple, TreeType] = {}

    @classmethod
    def get(cls, species, color, texture):
        key = (species, color, texture)
        if key not in cls._cache:
            cls._cache[key] = TreeType(*key)
        return cls._cache[key]

@dataclass
class Tree:
    x: int                 # extrinsic state
    y: int
    tree_type: TreeType   # shared intrinsic state

oak = TreeTypeFactory.get("oak", "green", "rough")
forest = [Tree(x, x * 2, oak) for x in range(10_000)]
assert all(tree.tree_type is oak for tree in forest)''',
"TreeType este imuabil și partajat. Coordonatele rămân în Tree. Optimizarea merită doar după măsurarea consumului real.",
"TreeType is immutable and shared. Coordinates stay in Tree. This optimization is justified only after measuring real memory usage."),

E("Structural", "Proxy", "Proxy (Intermediar)",
"Oferă un substitut cu aceeași interfață pentru a controla accesul la un obiect real.",
"Provides a substitute with the same interface to control access to a real object.",
"Adaugă încărcare întârziată, autorizare, cache, logare sau acces la distanță fără a schimba clientul.",
"Adds lazy loading, authorization, caching, logging, or remote access without changing the client.",
"Obiectul real este scump, sensibil sau remote, iar accesul trebuie interceptat într-un mod transparent.",
"The real object is expensive, sensitive, or remote, and access must be intercepted transparently.",
"Un card bancar reprezintă banii din cont și verifică accesul fără ca utilizatorul să transporte numerar.",
"A bank card stands in for money in an account and checks access without carrying cash.",
["Inițializarea trebuie amânată.", "Accesul necesită politici transversale.", "Clientul trebuie să vadă același contract."],
["Initialization should be delayed.", "Access needs cross-cutting policies.", "The client should see the same contract."],
["Proxy-ul ascunde latență sau erori importante.", "Un decorator sau middleware exprimă mai clar intenția."],
["The proxy hides important latency or failure behavior.", "A decorator or middleware expresses the intent more clearly."],
["Subject\nrequest()", "RealSubject", "Proxy", "Client"],
[(1,0,"implements"),(2,0,"implements"),(2,1,"controls"),(3,0,"uses")],
'''from abc import ABC, abstractmethod

class Image(ABC):
    @abstractmethod
    def display(self) -> str: ...

class HighResolutionImage(Image):
    def __init__(self, path):
        self.path = path
        self.data = f"loaded bytes for {path}"  # expensive
    def display(self): return f"displaying {self.path}"

class LazyImageProxy(Image):
    def __init__(self, path):
        self.path = path
        self._real = None
    def display(self):
        if self._real is None:
            self._real = HighResolutionImage(self.path)
        return self._real.display()

image = LazyImageProxy("poster.tiff")
print("Proxy created; file not loaded yet")
print(image.display())''',
"Proxy-ul păstrează aceeași interfață Image, dar creează obiectul real doar la primul display(). Clientul nu gestionează explicit lazy loading.",
"The proxy preserves the Image interface but creates the real object only on first display(). The client does not manage lazy loading explicitly."),

E("Behavioral", "Chain of Responsibility", "Chain of Responsibility (Lanț de responsabilitate)",
"Trimite o cerere printr-un lanț de handler-e până când unul o procesează sau lanțul se termină.",
"Passes a request through a chain of handlers until one handles it or the chain ends.",
"Decuplează emițătorul de receptor și permite compunerea dinamică a pașilor de procesare.",
"Decouples sender from receiver and allows dynamic composition of processing steps.",
"Emițătorul nu știe cine trebuie să trateze cererea, iar o secvență rigidă de if-uri este greu de extins.",
"The sender does not know who should handle the request, and a rigid if-chain is hard to extend.",
"O solicitare de cheltuială trece de manager, director și CFO până găsește nivelul cu autoritate suficientă.",
"An expense request moves through manager, director, and CFO until it reaches sufficient authority.",
["Mai mulți handler-i pot trata cererea.", "Ordinea se configurează la rulare.", "Un handler poate opri sau continua lanțul."],
["Several handlers may process the request.", "Order is configured at runtime.", "A handler may stop or continue the chain."],
["Trebuie garantat exact un receptor.", "Lanțul lung ar ascunde controlul și performanța."],
["Exactly one receiver must be guaranteed.", "A long chain would obscure control flow and performance."],
["Handler\nset_next()\nhandle()", "AuthHandler", "RateLimitHandler", "BusinessHandler", "Client"],
[(1,0,"extends"),(2,0,"extends"),(3,0,"extends"),(4,0,"starts"),(1,2,"next"),(2,3,"next")],
'''class Handler:
    def __init__(self): self.next = None
    def set_next(self, handler):
        self.next = handler
        return handler
    def handle(self, request):
        return self.next.handle(request) if self.next else "accepted"

class AuthHandler(Handler):
    def handle(self, request):
        if not request.get("user"):
            return "rejected: unauthenticated"
        return super().handle(request)

class AmountHandler(Handler):
    def handle(self, request):
        if request.get("amount", 0) > 1000:
            return "rejected: manual approval required"
        return super().handle(request)

auth = AuthHandler()
auth.set_next(AmountHandler())
print(auth.handle({"user": "Ana", "amount": 250}))''',
"Fiecare handler decide să oprească sau să delege. Lanțul se construiește explicit, iar clientul pornește procesarea din primul nod.",
"Each handler decides whether to stop or delegate. The chain is assembled explicitly, and the client starts at the first node."),

E("Behavioral", "Command", "Command (Comandă)",
"Încapsulează o cerere ca obiect, împreună cu datele necesare executării ei.",
"Encapsulates a request as an object together with the data needed to execute it.",
"Permite cozi, logare, retry, macrocomenzi și undo, decuplând inițiatorul de receptor.",
"Enables queues, logging, retry, macro commands, and undo while decoupling invoker from receiver.",
"Butonul UI sau scheduler-ul cunoaște direct metodele serviciului și nu poate stoca ori inversa operația.",
"A UI button or scheduler directly knows service methods and cannot store or reverse the operation.",
"Bonul unui restaurant reprezintă o comandă ce poate fi pusă în coadă, executată în bucătărie și anulată.",
"A restaurant ticket represents an order that can be queued, executed in the kitchen, and canceled.",
["Cererile trebuie stocate, programate sau reluate.", "Ai nevoie de undo/redo.", "Invocatorul trebuie separat de receptor."],
["Requests must be stored, scheduled, or retried.", "You need undo/redo.", "Invoker must be separated from receiver."],
["Operația este o singură apelare fără ciclu de viață.", "Numărul de clase ar depăși valoarea adăugată."],
["The operation is one direct call with no lifecycle.", "The number of classes would outweigh the benefit."],
["Invoker\ncommand", "Command\nexecute()\nundo()", "AddTextCommand", "Receiver\nDocument"],
[(0,1,"invokes"),(2,1,"implements"),(2,3,"acts on")],
'''from abc import ABC, abstractmethod

class Command(ABC):
    @abstractmethod
    def execute(self): ...
    @abstractmethod
    def undo(self): ...

class Document:
    def __init__(self): self.text = ""

class AddText(Command):
    def __init__(self, document, text):
        self.document, self.text = document, text
    def execute(self): self.document.text += self.text
    def undo(self): self.document.text = self.document.text[:-len(self.text)]

class Editor:
    def __init__(self): self.history = []
    def run(self, command):
        command.execute(); self.history.append(command)
    def undo(self):
        if self.history: self.history.pop().undo()

doc, editor = Document(), Editor()
editor.run(AddText(doc, "Hello"))
editor.run(AddText(doc, " world"))
editor.undo()
print(doc.text)''',
"Editor cunoaște doar contractul Command. Comanda păstrează receptorul și datele, ceea ce permite istoricul și inversarea operației.",
"Editor knows only the Command contract. The command stores receiver and data, enabling history and reversal."),

E("Behavioral", "Interpreter", "Interpreter (Interpretor)",
"Definește o reprezentare pentru gramatica unui limbaj simplu și un interpretor pentru propozițiile sale.",
"Defines a representation for a simple language grammar and an interpreter for its sentences.",
"Modelează reguli de domeniu ca un arbore de expresii evaluabile și combinabile.",
"Models domain rules as a tree of evaluable, composable expressions.",
"Regulile textuale simple sunt împrăștiate în condiții și nu pot fi compuse sau inspectate uniform.",
"Simple textual rules are scattered across conditionals and cannot be composed or inspected uniformly.",
"Un sistem de filtre interpretează expresii precum «premium AND active» pentru a selecta clienți.",
"A filtering system interprets expressions such as 'premium AND active' to select customers.",
["Gramatica este mică și stabilă.", "Expresiile formează natural un arbore.", "Claritatea este mai importantă decât performanța maximă."],
["The grammar is small and stable.", "Expressions naturally form a tree.", "Clarity matters more than maximum performance."],
["Limbajul este mare sau ambiguu; folosește un parser dedicat.", "Performanța cere compilare ori optimizare serioasă."],
["The language is large or ambiguous; use a dedicated parser.", "Performance requires compilation or serious optimization."],
["Expression\ninterpret(context)", "Variable", "And", "Or", "Context"],
[(1,0,"implements"),(2,0,"implements"),(3,0,"implements"),(0,4,"reads")],
'''from abc import ABC, abstractmethod

class Expression(ABC):
    @abstractmethod
    def interpret(self, context: dict) -> bool: ...

class Variable(Expression):
    def __init__(self, name): self.name = name
    def interpret(self, context): return bool(context.get(self.name))

class And(Expression):
    def __init__(self, left, right): self.left, self.right = left, right
    def interpret(self, context):
        return self.left.interpret(context) and self.right.interpret(context)

class Or(Expression):
    def __init__(self, left, right): self.left, self.right = left, right
    def interpret(self, context):
        return self.left.interpret(context) or self.right.interpret(context)

rule = And(Variable("premium"), Or(Variable("active"), Variable("trial")))
print(rule.interpret({"premium": True, "trial": True}))''',
"Regula este un arbore de obiecte. Nodurile terminale citesc contextul, iar nodurile compuse combină rezultatele conform gramaticii.",
"The rule is an object tree. Terminal nodes read context, while composite nodes combine results according to the grammar."),

E("Behavioral", "Iterator", "Iterator (Iterator)",
"Oferă acces secvențial la elementele unei colecții fără a expune reprezentarea ei internă.",
"Provides sequential access to collection elements without exposing internal representation.",
"Separă logica de parcurgere de colecție și permite strategii multiple de traversare.",
"Separates traversal logic from the collection and allows multiple traversal strategies.",
"Clientul depinde de indici, noduri sau structura internă și trebuie rescris când colecția se schimbă.",
"The client depends on indexes, nodes, or internal structure and must be rewritten when the collection changes.",
"Un ghid oferă un traseu prin muzeu fără a expune organizarea depozitului sau baza de date.",
"A guide provides a route through a museum without exposing storage organization or database details.",
["Colecția are o structură complexă.", "Ai nevoie de parcurgeri diferite.", "Vrei API-ul idiomatic for în Python."],
["The collection has a complex structure.", "You need different traversals.", "You want Python's idiomatic for API."],
["O listă simplă oferă deja iterarea necesară.", "Iteratorul custom nu adaugă reguli sau encapsulare."],
["A simple list already offers the needed iteration.", "A custom iterator adds no rule or encapsulation."],
["Iterable\n__iter__()", "Iterator\n__next__()", "Playlist", "ReverseIterator", "Client"],
[(2,0,"implements"),(0,1,"creates"),(3,1,"implements"),(4,0,"for")],
'''class Playlist:
    def __init__(self, songs): self._songs = list(songs)
    def __iter__(self):
        return iter(self._songs)  # forward strategy
    def reversed(self):
        return ReversePlaylistIterator(self._songs)

class ReversePlaylistIterator:
    def __init__(self, songs):
        self._songs = songs
        self._index = len(songs)
    def __iter__(self): return self
    def __next__(self):
        self._index -= 1
        if self._index < 0: raise StopIteration
        return self._songs[self._index]

playlist = Playlist(["Intro", "Theme", "Finale"])
print(list(playlist))
print(list(playlist.reversed()))''',
"Protocolul Python cere __iter__ și __next__. ReversePlaylistIterator păstrează starea parcurgerii fără să expună lista clientului.",
"Python's protocol requires __iter__ and __next__. ReversePlaylistIterator keeps traversal state without exposing the list to the client."),

E("Behavioral", "Mediator", "Mediator (Mediator)",
"Centralizează comunicarea dintre obiecte, astfel încât acestea să nu se refere direct unele la altele.",
"Centralizes communication among objects so they do not refer to one another directly.",
"Reduce dependențele de tip many-to-many și mută coordonarea într-un obiect explicit.",
"Reduces many-to-many dependencies and moves coordination into an explicit object.",
"Componentele unui formular sau serviciile unui flux se apelează reciproc, generând o rețea greu de modificat.",
"Form components or workflow services call one another, producing a network that is hard to change.",
"Turnul de control coordonează avioanele; piloții nu negociază direct cu toate celelalte aeronave.",
"An air-traffic tower coordinates aircraft; pilots do not negotiate directly with every other plane.",
["Multe obiecte comunică în mod complex.", "Regulile de coordonare se schimbă împreună.", "Colegii trebuie reutilizați în contexte diferite."],
["Many objects communicate in complex ways.", "Coordination rules change together.", "Colleagues should be reusable in different contexts."],
["Mediatorul devine un God Object.", "Comunicarea directă dintre două obiecte este simplă și stabilă."],
["The mediator becomes a God Object.", "Direct communication between two objects is simple and stable."],
["Mediator\nnotify(sender,event)", "DialogMediator", "Component", "Button", "TextBox"],
[(1,0,"implements"),(3,2,"extends"),(4,2,"extends"),(2,0,"notifies"),(1,2,"coordinates")],
'''class DialogMediator:
    def __init__(self):
        self.name = TextBox(self)
        self.submit = Button(self)
        self.message = ""
    def notify(self, sender, event):
        if sender is self.name and event == "changed":
            self.submit.enabled = bool(self.name.text.strip())
        elif sender is self.submit and event == "click":
            self.message = f"Saved: {self.name.text}"

class Component:
    def __init__(self, mediator): self.mediator = mediator

class TextBox(Component):
    def __init__(self, mediator): super().__init__(mediator); self.text = ""
    def change(self, text):
        self.text = text; self.mediator.notify(self, "changed")

class Button(Component):
    def __init__(self, mediator): super().__init__(mediator); self.enabled = False
    def click(self):
        if self.enabled: self.mediator.notify(self, "click")

dialog = DialogMediator()
dialog.name.change("Ana"); dialog.submit.click()
print(dialog.message)''',
"Componentele raportează evenimente mediatorului. Acesta decide reacțiile și ține componentele independente una de alta.",
"Components report events to the mediator. It decides reactions and keeps components independent from one another."),

E("Behavioral", "Memento", "Memento (Amintire)",
"Capturează starea internă a unui obiect pentru restaurare ulterioară, fără a-i încălca încapsularea.",
"Captures an object's internal state for later restoration without violating encapsulation.",
"Oferă snapshot-uri pentru undo, checkpoint și rollback, menținând proprietatea stării în obiectul original.",
"Provides snapshots for undo, checkpoints, and rollback while keeping state ownership in the originator.",
"Codul de istoric ar trebui altfel să cunoască și să modifice câmpurile private ale obiectului.",
"History code would otherwise need to know and modify the object's private fields.",
"Un joc salvează poziția, energia și inventarul într-un checkpoint care poate fi restaurat.",
"A game saves position, health, and inventory in a checkpoint that can be restored.",
["Ai nevoie de snapshot sau undo.", "Starea poate fi copiată rezonabil.", "Încapsularea trebuie păstrată."],
["You need snapshots or undo.", "State can be copied at reasonable cost.", "Encapsulation must be preserved."],
["Starea este uriașă sau conține resurse externe.", "Event sourcing oferă mai bine istoricul cerut."],
["State is huge or contains external resources.", "Event sourcing better fits the required history."],
["Originator\nsave()\nrestore()", "Memento\nstate", "Caretaker\nhistory"],
[(0,1,"creates/restores"),(2,1,"stores")],
'''from dataclasses import dataclass

@dataclass(frozen=True)
class EditorMemento:
    text: str
    cursor: int

class Editor:
    def __init__(self): self._text, self._cursor = "", 0
    def type(self, value):
        self._text = self._text[:self._cursor] + value + self._text[self._cursor:]
        self._cursor += len(value)
    def save(self): return EditorMemento(self._text, self._cursor)
    def restore(self, memento):
        self._text, self._cursor = memento.text, memento.cursor
    def __str__(self): return self._text

editor = Editor()
editor.type("draft")
checkpoint = editor.save()
editor.type(" mistake")
editor.restore(checkpoint)
print(editor)''',
"Memento este imuabil. Caretaker-ul poate stoca snapshot-ul, dar restaurarea se face prin Editor, singurul care interpretează starea.",
"The memento is immutable. A caretaker may store it, but restoration goes through Editor, the only object that interprets the state."),

E("Behavioral", "Observer", "Observer (Observator)",
"Definește o dependență one-to-many: când subiectul se schimbă, abonații sunt notificați.",
"Defines a one-to-many dependency: when the subject changes, subscribers are notified.",
"Distribuie evenimente fără ca emitentul să cunoască implementările consumatorilor.",
"Distributes events without the publisher knowing subscriber implementations.",
"Mai multe componente trebuie actualizate după aceeași schimbare, iar apelurile directe creează cuplare și ordine rigidă.",
"Several components must react to the same change, and direct calls create coupling and rigid order.",
"Abonații unui canal primesc notificări când este publicat un episod nou.",
"Channel subscribers receive notifications when a new episode is published.",
["Numărul și tipul receptorilor se schimbă dinamic.", "Sistemul este orientat pe evenimente.", "Consistența eventuală este acceptabilă."],
["Receiver count and type change dynamically.", "The system is event-driven.", "Eventual consistency is acceptable."],
["Ordinea strictă și tranzacția atomică sunt obligatorii.", "Evenimentele ascund un flux care ar fi mai clar direct."],
["Strict ordering and atomic transaction are mandatory.", "Events hide a flow that would be clearer as direct calls."],
["Subject\nsubscribe()\nnotify()", "ConcreteSubject", "Observer\nupdate(event)", "EmailObserver", "AuditObserver"],
[(1,0,"extends"),(0,2,"notifies many"),(3,2,"implements"),(4,2,"implements")],
'''from collections import defaultdict
from collections.abc import Callable

class EventBus:
    def __init__(self): self._subscribers = defaultdict(list)
    def subscribe(self, event: str, callback: Callable):
        self._subscribers[event].append(callback)
    def publish(self, event: str, payload):
        for callback in tuple(self._subscribers[event]):
            callback(payload)

bus = EventBus()
bus.subscribe("order.created", lambda order: print("email", order["id"]))
bus.subscribe("order.created", lambda order: print("audit", order["id"]))
bus.publish("order.created", {"id": 1042})''',
"EventBus păstrează lista de abonați pe tip de eveniment. Copia tuple evită probleme dacă lista se schimbă în timpul notificării.",
"EventBus stores subscribers by event type. The tuple snapshot avoids issues if subscriptions change during notification."),

E("Behavioral", "State", "State (Stare)",
"Permite unui obiect să-și schimbe comportamentul când starea internă se schimbă, delegând către obiecte-stare.",
"Allows an object to change behavior when internal state changes by delegating to state objects.",
"Transformă condițiile dependente de stare într-o mașină de stări explicită și extensibilă.",
"Turns state-dependent conditionals into an explicit, extensible state machine.",
"Metodele conțin aceleași ramuri if status == ..., iar tranzițiile valide sunt greu de urmărit.",
"Methods repeat if status == ... branches, and valid transitions are hard to track.",
"Un document trece prin Draft, Moderation și Published; acțiunea publish are reguli diferite în fiecare stare.",
"A document moves through Draft, Moderation, and Published; publish behaves differently in each state.",
["Comportamentul variază mult după stare.", "Există tranziții și reguli explicite.", "Condițiile încep să se repete."],
["Behavior varies substantially by state.", "There are explicit transitions and rules.", "Conditionals start repeating."],
["Există doar două stări triviale.", "Tranzițiile sunt mai clare ca tabel de date."],
["There are only two trivial states.", "Transitions are clearer as a data table."],
["Context\nstate\npublish()", "State\npublish(context)", "Draft", "Moderation", "Published"],
[(0,1,"delegates"),(2,1,"implements"),(3,1,"implements"),(4,1,"implements"),(2,3,"transition"),(3,4,"transition")],
'''from abc import ABC, abstractmethod

class State(ABC):
    @abstractmethod
    def publish(self, document): ...

class Draft(State):
    def publish(self, document):
        document.state = Moderation()
        return "sent to moderation"

class Moderation(State):
    def publish(self, document):
        document.state = Published()
        return "published"

class Published(State):
    def publish(self, document): return "already published"

class Document:
    def __init__(self): self.state = Draft()
    def publish(self): return self.state.publish(self)

doc = Document()
print(doc.publish())
print(doc.publish())
print(doc.publish())''',
"Document deleagă comportamentul și permite stării să inițieze tranziția. Fiecare clasă conține doar regulile propriei stări.",
"Document delegates behavior and lets the state initiate transition. Each class contains only the rules for its own state."),

E("Behavioral", "Strategy", "Strategy (Strategie)",
"Definește o familie de algoritmi interschimbabili și îi încapsulează în spatele aceluiași contract.",
"Defines a family of interchangeable algorithms and encapsulates them behind one contract.",
"Permite alegerea sau înlocuirea algoritmului fără modificarea contextului care îl folosește.",
"Allows selection or replacement of an algorithm without changing the context that uses it.",
"O clasă conține ramuri pentru toate variantele de calcul și se modifică la fiecare algoritm nou.",
"A class contains branches for every calculation variant and changes whenever a new algorithm is added.",
"O aplicație de navigație alege traseu rapid, economic sau pentru bicicletă, păstrând aceeași destinație.",
"A navigation app chooses fastest, economical, or bicycle routing while keeping the same destination.",
["Algoritmii au același scop și contract.", "Alegerea se face la rulare.", "Vrei să testezi algoritmii separat."],
["Algorithms share one purpose and contract.", "Selection happens at runtime.", "You want to test algorithms independently."],
["Există o singură variație foarte mică.", "Clientul nu poate alege informat strategia."],
["There is one tiny variation.", "The client cannot make an informed strategy choice."],
["Context\nstrategy", "Strategy\ncalculate()", "RegularPrice", "VipPrice"],
[(0,1,"uses"),(2,1,"implements"),(3,1,"implements")],
'''from typing import Protocol

class Discount(Protocol):
    def apply(self, total: float) -> float: ...

class RegularDiscount:
    def apply(self, total): return total

class VipDiscount:
    def apply(self, total): return total * 0.85

class Checkout:
    def __init__(self, discount: Discount): self.discount = discount
    def total(self, subtotal: float) -> float:
        return round(self.discount.apply(subtotal), 2)

regular = Checkout(RegularDiscount())
vip = Checkout(VipDiscount())
print(regular.total(100), vip.total(100))''',
"Protocol exprimă contractul prin structural typing. Checkout nu conține condiții despre tipul clientului; strategia este injectată.",
"Protocol expresses the contract through structural typing. Checkout contains no customer-type conditionals; the strategy is injected."),

E("Behavioral", "Template Method", "Template Method (Metodă șablon)",
"Definește scheletul unui algoritm într-o metodă de bază, lăsând anumiți pași subclaselor.",
"Defines an algorithm skeleton in a base method while leaving selected steps to subclasses.",
"Reutilizează ordinea invariantă a unui proces și permite personalizarea controlată a pașilor.",
"Reuses the invariant order of a process while allowing controlled customization of steps.",
"Mai multe fluxuri repetă aceeași secvență, dar diferă în unul sau două puncte.",
"Several workflows repeat the same sequence but differ at one or two points.",
"Rețeta unei băuturi fierbinți fierbe apa, prepară ingredientul, toarnă și adaugă opțional garnitură.",
"A hot-drink recipe boils water, brews an ingredient, pours, and optionally adds a topping.",
["Ordinea pașilor este stabilă.", "Subclasele personalizează puncte bine definite.", "Framework-ul trebuie să controleze fluxul."],
["Step order is stable.", "Subclasses customize well-defined points.", "A framework should control the flow."],
["Compoziția Strategy ar fi mai flexibilă.", "Subclasele ar trebui să suprascrie majoritatea algoritmului."],
["Strategy composition would be more flexible.", "Subclasses would override most of the algorithm."],
["DataImporter\nimport_data()", "CSVImporter", "JSONImporter", "hook()"],
[(1,0,"extends"),(2,0,"extends"),(0,3,"optional")],
'''from abc import ABC, abstractmethod

class DataImporter(ABC):
    def import_data(self, source):
        raw = self.read(source)
        rows = self.parse(raw)
        valid = [row for row in rows if self.validate(row)]
        self.save(valid)
        return len(valid)

    @abstractmethod
    def read(self, source): ...
    @abstractmethod
    def parse(self, raw): ...
    def validate(self, row): return bool(row)
    def save(self, rows): print("saved", rows)

class CSVImporter(DataImporter):
    def read(self, source): return source
    def parse(self, raw): return [line.split(",") for line in raw.splitlines()]

count = CSVImporter().import_data("Ana,10\\nBob,20")
print(count)''',
"import_data() fixează algoritmul. read() și parse() sunt obligatorii; validate() și save() oferă implementări implicite sau hook-uri.",
"import_data() fixes the algorithm. read() and parse() are mandatory; validate() and save() provide defaults or hooks."),

E("Behavioral", "Visitor", "Visitor (Vizitator)",
"Separă o operație de structura obiectelor asupra cărora operează, folosind double dispatch.",
"Separates an operation from the object structure it operates on, using double dispatch.",
"Permite adăugarea frecventă de operații peste o ierarhie stabilă fără modificarea fiecărei clase cu logica noii operații.",
"Allows frequent addition of operations over a stable hierarchy without adding each operation to every element class.",
"Exportul, validarea și raportarea poluează clasele de domeniu sau necesită verificări repetate de tip.",
"Export, validation, and reporting pollute domain classes or require repeated type checks.",
"Un inspector vizitează fiecare tip de clădire și aplică reguli specifice fără a modifica clădirile.",
"An inspector visits each building type and applies specific rules without modifying buildings.",
["Tipurile de elemente sunt stabile.", "Operațiile noi apar frecvent.", "Operația diferă clar după tipul concret."],
["Element types are stable.", "New operations appear frequently.", "The operation clearly varies by concrete type."],
["Ierarhia de elemente se schimbă des.", "Limbajul oferă pattern matching mai simplu pentru un caz mic."],
["The element hierarchy changes often.", "The language offers simpler pattern matching for a small case."],
["Element\naccept(visitor)", "Circle", "Rectangle", "Visitor\nvisit_circle()\nvisit_rectangle()", "AreaVisitor"],
[(1,0,"implements"),(2,0,"implements"),(0,3,"dispatches"),(4,3,"implements")],
'''from dataclasses import dataclass
from math import pi

@dataclass
class Circle:
    radius: float
    def accept(self, visitor): return visitor.visit_circle(self)

@dataclass
class Rectangle:
    width: float
    height: float
    def accept(self, visitor): return visitor.visit_rectangle(self)

class AreaVisitor:
    def visit_circle(self, shape): return pi * shape.radius ** 2
    def visit_rectangle(self, shape): return shape.width * shape.height

class JsonVisitor:
    def visit_circle(self, shape): return {"type": "circle", "radius": shape.radius}
    def visit_rectangle(self, shape):
        return {"type": "rectangle", "width": shape.width, "height": shape.height}

shapes = [Circle(2), Rectangle(3, 4)]
print([shape.accept(AreaVisitor()) for shape in shapes])''',
"accept() realizează al doilea dispatch: tipul elementului alege metoda corectă a vizitatorului. Operațiile Area și JSON rămân separate.",
"accept() performs the second dispatch: the element type selects the correct visitor method. Area and JSON operations remain separate."),

E("SOLID", "Single Responsibility Principle", "S - Single Responsibility Principle (SRP)",
"Un modul sau o clasă trebuie să aibă un singur motiv important de schimbare, adică să servească unui singur actor sau unei singure responsabilități.",
"A module or class should have one important reason to change, serving one actor or one responsibility.",
"Crește coeziunea și separă regulile de business de prezentare, persistență și infrastructură.",
"Increases cohesion and separates business rules from presentation, persistence, and infrastructure.",
"O clasă care calculează factura, o salvează și o trimite pe email se schimbă din trei motive independente.",
"A class that calculates an invoice, stores it, and emails it changes for three independent reasons.",
"Într-un restaurant, bucătarul gătește, casierul încasează, iar curierul livrează; fiecare rol are alt motiv de schimbare.",
"In a restaurant, the cook prepares food, the cashier collects payment, and the courier delivers; each role changes for different reasons.",
["Clasa combină politici aparținând unor echipe sau actori diferiți.", "Testele necesită prea multe dependențe nelegate.", "Numele clasei conține frecvent «and»."],
["A class combines policies owned by different teams or actors.", "Tests require many unrelated dependencies.", "The class name frequently contains 'and'."],
["Nu separa mecanic fiecare metodă într-o clasă.", "Responsabilitatea este despre motive de schimbare, nu despre numărul de metode."],
["Do not mechanically split every method into a class.", "Responsibility is about reasons to change, not method count."],
["InvoiceService\ncalculate()", "InvoiceRepository\nsave()", "InvoiceMailer\nsend()", "Application"],
[(3,0,"uses"),(3,1,"uses"),(3,2,"uses")],
'''from dataclasses import dataclass

@dataclass
class Invoice:
    items: list[tuple[str, float]]

class InvoiceCalculator:
    def total(self, invoice: Invoice) -> float:
        return sum(price for _, price in invoice.items)

class InvoiceRepository:
    def save(self, invoice: Invoice) -> None:
        print("stored", invoice)

class InvoiceMailer:
    def send(self, invoice: Invoice, address: str) -> None:
        print("emailed", address)

invoice = Invoice([("Book", 25), ("Pen", 3)])
print(InvoiceCalculator().total(invoice))
InvoiceRepository().save(invoice)
InvoiceMailer().send(invoice, "ana@example.com")''',
"Calculul, persistența și comunicarea sunt separate. Schimbarea bazei de date nu atinge regula de total, iar schimbarea emailului nu afectează salvarea.",
"Calculation, persistence, and communication are separate. Changing the database does not touch totals, and changing email does not affect storage."),

E("SOLID", "Open/Closed Principle", "O - Open/Closed Principle (OCP)",
"Entitățile software trebuie să fie deschise pentru extensie, dar închise pentru modificarea codului stabil.",
"Software entities should be open for extension but closed for modification of stable code.",
"Permite adăugarea de comportamente prin abstracții, compoziție sau configurare, reducând riscul regresiilor.",
"Allows behavior to be added through abstractions, composition, or configuration, reducing regression risk.",
"Un bloc if/elif central crește pentru fiecare tip nou și trebuie redeschis, retestat și redistribuit.",
"A central if/elif block grows for every new type and must be reopened, retested, and redeployed.",
"O priză standard acceptă aparate noi care respectă contractul, fără ca instalația din perete să fie refăcută.",
"A standard outlet accepts new compliant appliances without rebuilding the wall installation.",
["Variația este previzibilă și există un contract stabil.", "Plugin-urile sau strategiile se adaugă independent.", "Codul central este sensibil și matur."],
["Variation is predictable and a stable contract exists.", "Plugins or strategies are added independently.", "Core code is sensitive and mature."],
["Nu introduce abstracții pentru schimbări speculative.", "Uneori modificarea directă este cea mai simplă și sigură soluție."],
["Do not add abstractions for speculative changes.", "Sometimes direct modification is the simplest and safest solution."],
["AreaCalculator", "Shape\narea()", "Circle", "Rectangle", "NewShape"],
[(0,1,"uses"),(2,1,"implements"),(3,1,"implements"),(4,1,"extends system")],
'''from typing import Protocol
from dataclasses import dataclass
from math import pi

class Shape(Protocol):
    def area(self) -> float: ...

@dataclass
class Circle:
    radius: float
    def area(self): return pi * self.radius ** 2

@dataclass
class Rectangle:
    width: float
    height: float
    def area(self): return self.width * self.height

def total_area(shapes: list[Shape]) -> float:
    return sum(shape.area() for shape in shapes)

# A Triangle can be added without changing total_area().
print(total_area([Circle(2), Rectangle(3, 4)]))''',
"total_area depinde de contract, nu de tipuri concrete. O formă nouă se extinde prin area(), fără modificarea funcției stabile.",
"total_area depends on the contract, not concrete types. A new shape extends the system through area() without changing the stable function."),

E("SOLID", "Liskov Substitution Principle", "L - Liskov Substitution Principle (LSP)",
"Orice obiect al unui subtip trebuie să poată înlocui tipul de bază fără a încălca așteptările corecte ale clientului.",
"Any subtype object must replace its base type without violating the client's valid expectations.",
"Protejează contractele: precondițiile nu devin mai stricte, postcondițiile nu devin mai slabe, iar invariantele se păstrează.",
"Protects contracts: preconditions do not become stronger, postconditions do not become weaker, and invariants remain valid.",
"Moștenirea este folosită doar pentru reutilizare, dar subclasa aruncă erori sau schimbă sensul operațiilor promise.",
"Inheritance is used merely for reuse, but the subtype throws errors or changes the meaning of promised operations.",
"Dacă un vehicul este declarat «alimentabil», o bicicletă nu trebuie forțată în acel contract; se folosesc capabilități separate.",
"If a vehicle is declared 'refuelable', a bicycle should not be forced into that contract; separate capabilities are used.",
["Proiectezi ierarhii și protocoale.", "O subclasă refuză operații moștenite.", "Testele clientului eșuează doar pentru anumite subtipuri."],
["You design hierarchies and protocols.", "A subtype refuses inherited operations.", "Client tests fail only for certain subtypes."],
["Nu presupune că orice relație «is-a» din limbajul natural este substituibilă comportamental.", "Preferă compoziția când contractul comun este slab."],
["Do not assume every natural-language 'is-a' relation is behaviorally substitutable.", "Prefer composition when the common contract is weak."],
["Bird\nmove()", "FlyingBird\nfly()", "Sparrow", "Penguin", "Client"],
[(1,0,"extends"),(2,1,"implements"),(3,0,"implements"),(4,0,"uses safely")],
'''from typing import Protocol

class Bird(Protocol):
    def move(self) -> str: ...

class FlyingBird(Bird, Protocol):
    def fly(self) -> str: ...

class Sparrow:
    def move(self): return "hops"
    def fly(self): return "flies"

class Penguin:
    def move(self): return "swims"

def relocate(bird: Bird) -> str:
    return bird.move()  # valid for every Bird

def release_to_sky(bird: FlyingBird) -> str:
    return bird.fly()   # only promises flying capability

print(relocate(Penguin()))
print(release_to_sky(Sparrow()))''',
"Contractele sunt împărțite după capabilitate. Penguin este Bird, dar nu FlyingBird; niciun client nu primește o promisiune falsă.",
"Contracts are split by capability. Penguin is a Bird but not a FlyingBird; no client receives a false promise."),

E("SOLID", "Interface Segregation Principle", "I - Interface Segregation Principle (ISP)",
"Clienții nu trebuie obligați să depindă de metode pe care nu le folosesc; sunt preferate interfețe mici, orientate pe rol.",
"Clients should not be forced to depend on methods they do not use; small, role-oriented interfaces are preferred.",
"Reduce implementările goale, excepțiile «not supported» și impactul schimbărilor asupra clienților neinteresați.",
"Reduces empty implementations, 'not supported' exceptions, and change impact on unrelated clients.",
"O interfață Worker cere work(), eat() și sleep(), deși un robot poate lucra, dar nu mănâncă.",
"A Worker interface requires work(), eat(), and sleep(), although a robot can work but does not eat.",
"Un aparat multifuncțional oferă contracte separate pentru imprimare, scanare și fax; modelele simple implementează doar ce pot face.",
"A multifunction device exposes separate printing, scanning, and fax contracts; simple models implement only their capabilities.",
["Implementările aruncă NotImplementedError.", "Clienții folosesc doar subseturi stabile.", "Interfața crește din motive independente."],
["Implementations throw NotImplementedError.", "Clients use only stable subsets.", "The interface grows for unrelated reasons."],
["Nu fragmenta până la interfețe fără sens.", "Păstrează împreună operațiile care formează o singură capabilitate coerentă."],
["Do not fragment into meaningless interfaces.", "Keep operations that form one coherent capability together."],
["Printer\nprint_doc()", "Scanner\nscan()", "BasicPrinter", "MultiFunctionDevice", "Client"],
[(2,0,"implements"),(3,0,"implements"),(3,1,"implements"),(4,0,"depends only on")],
'''from typing import Protocol

class Printer(Protocol):
    def print_document(self, text: str) -> None: ...

class Scanner(Protocol):
    def scan(self) -> str: ...

class BasicPrinter:
    def print_document(self, text): print("printing", text)

class MultiFunctionDevice:
    def print_document(self, text): print("printing", text)
    def scan(self): return "scanned image"

def print_report(device: Printer):
    device.print_document("Quarterly report")

def archive_paper(device: Scanner):
    return device.scan()

print_report(BasicPrinter())
print(archive_paper(MultiFunctionDevice()))''',
"Fiecare funcție depinde numai de capabilitatea necesară. BasicPrinter nu implementează metode fictive, iar dispozitivul complex compune ambele roluri.",
"Each function depends only on the capability it needs. BasicPrinter implements no fake methods, while the complex device composes both roles."),

E("SOLID", "Dependency Inversion Principle", "D - Dependency Inversion Principle (DIP)",
"Modulele de nivel înalt nu trebuie să depindă de module de nivel jos; ambele depind de abstracții, iar detaliile depind de politici.",
"High-level modules should not depend on low-level modules; both depend on abstractions, and details depend on policies.",
"Păstrează regulile de business independente de baze de date, rețele, framework-uri și mecanisme de livrare.",
"Keeps business rules independent of databases, networks, frameworks, and delivery mechanisms.",
"Serviciul de business creează direct un client SQL sau SMTP, devenind greu de testat și schimbat.",
"A business service directly creates an SQL or SMTP client, becoming difficult to test and replace.",
"Un corp de iluminat depinde de standardul soclului, nu de fabrica unui anumit bec; becurile se adaptează standardului.",
"A lamp depends on a socket standard, not a particular bulb factory; bulbs conform to the standard.",
["Regula de business importă infrastructură concretă.", "Testele au nevoie de rețea sau bază de date.", "Implementarea trebuie aleasă prin configurare."],
["Business rules import concrete infrastructure.", "Tests require a network or database.", "Implementation should be selected by configuration."],
["Nu crea o abstracție fără cel puțin o limită clară.", "Injecția excesivă poate face compoziția greu de urmărit."],
["Do not create an abstraction without a clear boundary.", "Excessive injection can make composition hard to follow."],
["OrderService\nplace()", "OrderRepository\nsave()", "SqlOrderRepository", "MemoryOrderRepository", "Composition Root"],
[(0,1,"depends on"),(2,1,"implements"),(3,1,"implements"),(4,0,"injects"),(4,2,"creates")],
'''from typing import Protocol
from dataclasses import dataclass

@dataclass
class Order:
    id: int
    total: float

class OrderRepository(Protocol):
    def save(self, order: Order) -> None: ...

class OrderService:
    def __init__(self, repository: OrderRepository):
        self.repository = repository
    def place(self, order: Order):
        if order.total <= 0:
            raise ValueError("total must be positive")
        self.repository.save(order)

class MemoryOrderRepository:
    def __init__(self): self.orders = []
    def save(self, order): self.orders.append(order)

repo = MemoryOrderRepository()       # composition root
service = OrderService(repo)
service.place(Order(1042, 49.90))
print(repo.orders)''',
"OrderService definește politica și depinde de protocol. Detaliul MemoryOrderRepository este injectat la marginea aplicației și poate fi înlocuit cu SQL.",
"OrderService owns policy and depends on a protocol. The MemoryOrderRepository detail is injected at the application edge and can be replaced by SQL."),
]

# Canonical GoF catalog order, followed by SOLID. Refactoring.Guru uses a
# different order and omits Interpreter from its public catalog.
CATALOG_ORDER = [
    "Abstract Factory", "Builder", "Factory Method", "Prototype", "Singleton",
    "Adapter", "Bridge", "Composite", "Decorator", "Facade", "Flyweight", "Proxy",
    "Chain of Responsibility", "Command", "Interpreter", "Iterator", "Mediator",
    "Memento", "Observer", "State", "Strategy", "Template Method", "Visitor",
    "Single Responsibility Principle", "Open/Closed Principle",
    "Liskov Substitution Principle", "Interface Segregation Principle",
    "Dependency Inversion Principle",
]
_entries_by_name = {entry.name: entry for entry in ENTRIES}
ENTRIES = [_entries_by_name[name] for name in CATALOG_ORDER]


def A(slug, aliases, participants, ro_benefit, en_benefit, ro_tradeoff,
      en_tradeoff, ro_relation, en_relation, on_site=True):
    return {
        "slug": slug,
        "aliases": aliases,
        "participants": participants,
        "ro_benefit": ro_benefit,
        "en_benefit": en_benefit,
        "ro_tradeoff": ro_tradeoff,
        "en_tradeoff": en_tradeoff,
        "ro_relation": ro_relation,
        "en_relation": en_relation,
        "on_site": on_site,
    }


# Concise, original summaries aligned with the public Refactoring.Guru catalog.
# They preserve concepts and vocabulary without copying the site's prose.
RG_ALIGN = {
    "Factory Method": A(
        "factory-method", "Virtual Constructor",
        "Creator; Concrete Creator; Product; Concrete Product; Client",
        "Decuplează creatorul de produsele concrete, centralizează crearea și permite extensii fără schimbarea clientului.",
        "Decouples creators from concrete products, centralizes construction, and enables extensions without changing clients.",
        "Poate introduce multe subclase Creator și o ierarhie disproporționată pentru un caz simplu.",
        "May introduce many Creator subclasses and an oversized hierarchy for a simple case.",
        "Este adesea punctul de pornire înainte de Abstract Factory, Prototype sau Builder; Template Method îl poate folosi drept pas extensibil.",
        "Often a starting point before Abstract Factory, Prototype, or Builder; Template Method may use it as an extension step."),
    "Abstract Factory": A(
        "abstract-factory", "",
        "Abstract Factory; Concrete Factories; Abstract Products; Concrete Products; Client",
        "Garantează compatibilitatea produselor din aceeași familie și izolează clientul de clasele concrete.",
        "Keeps products from one family compatible and isolates clients from concrete classes.",
        "Adăugarea unui nou tip de produs cere schimbarea tuturor fabricilor, iar numărul de interfețe crește.",
        "Adding a new product kind changes every factory, and the number of interfaces grows.",
        "Este construită frecvent din Factory Methods; poate folosi Prototype, iar Abstract Factory se concentrează pe familii, nu pe pașii de construcție ai Builder.",
        "Often built from Factory Methods; it can use Prototype, while Abstract Factory targets families rather than Builder's construction steps."),
    "Builder": A(
        "builder", "",
        "Builder; Concrete Builders; Products; Director; Client",
        "Construiește controlat, poate amâna sau repeta pași și reutilizează aceeași secvență pentru reprezentări diferite.",
        "Provides controlled construction, can defer or repeat steps, and reuses one sequence for different representations.",
        "Mărește numărul de clase și nu merită pentru obiecte simple cu puține configurații.",
        "Increases the class count and is not worthwhile for simple objects with few configurations.",
        "Poate construi arbori Composite; Abstract Factory produce familii imediat, în timp ce Builder asamblează produsul pas cu pas.",
        "Can construct Composite trees; Abstract Factory produces families at once, while Builder assembles a product step by step."),
    "Prototype": A(
        "prototype", "Clone",
        "Prototype; Concrete Prototype; Prototype Registry; Client",
        "Clonează fără cuplare la clase concrete, reutilizează configurații și evită inițializarea repetată.",
        "Clones without concrete-class coupling, reuses configurations, and avoids repeated initialization.",
        "Copierea profundă a grafurilor cu referințe circulare sau resurse externe poate fi dificilă.",
        "Deep-copying graphs with circular references or external resources can be difficult.",
        "Poate alimenta Abstract Factory și poate salva copii ale Command-urilor; Memento salvează stare, nu creează obiecte configurate pentru utilizare generală.",
        "Can power Abstract Factory and preserve Command copies; Memento saves state rather than producing configured general-purpose objects."),
    "Singleton": A(
        "singleton", "",
        "Singleton; static instance accessor; Client",
        "Asigură o singură instanță, un punct de acces și inițializare întârziată.",
        "Ensures one instance, an access point, and lazy initialization.",
        "Poate ascunde dependențe globale, încalcă SRP, complică testarea și necesită atenție în concurență.",
        "Can hide global dependencies, violate SRP, complicate tests, and require concurrency care.",
        "Facade poate deveni Singleton; Flyweight poate avea multe obiecte partajate, pe când Singleton garantează exact o instanță.",
        "A Facade can become a Singleton; Flyweight may have many shared objects, while Singleton guarantees exactly one instance."),
    "Adapter": A(
        "adapter", "Wrapper",
        "Client Interface; Client; Adapter; Service/Adaptee",
        "Separă conversia de business logic și permite integrarea unei clase legacy sau externe fără schimbarea clientului.",
        "Separates conversion from business logic and integrates legacy or third-party classes without changing clients.",
        "Adaugă indirecție și poate deveni inutil dacă serviciul poate fi modificat direct.",
        "Adds indirection and may be unnecessary when the service can be changed directly.",
        "Adapter repară o incompatibilitate existentă; Bridge este proiectat în avans. Față de Decorator, Adapter schimbă interfața.",
        "Adapter fixes an existing mismatch; Bridge is designed up front. Unlike Decorator, Adapter changes the interface."),
    "Bridge": A(
        "bridge", "",
        "Abstraction; Refined Abstraction; Implementation; Concrete Implementations",
        "Permite extensia independentă a abstracțiilor și implementărilor și ascunde detaliile platformei.",
        "Lets abstractions and implementations evolve independently while hiding platform details.",
        "Crește complexitatea pentru clase foarte coezive sau pentru o singură dimensiune de variație.",
        "Adds complexity for highly cohesive classes or a single variation dimension.",
        "Bridge separă două dimensiuni planificate; Adapter conectează ulterior interfețe incompatibile. Poate fi combinat cu Abstract Factory.",
        "Bridge separates two planned dimensions; Adapter later connects incompatible interfaces. It can be combined with Abstract Factory."),
    "Composite": A(
        "composite", "Object Tree",
        "Component; Leaf; Container/Composite; Client",
        "Aplică uniform polimorfismul și recursia asupra arborilor și permite adăugarea de noi tipuri de componente.",
        "Applies polymorphism and recursion uniformly to trees and allows new component types.",
        "Interfața comună poate deveni prea generală dacă frunzele și containerele diferă mult.",
        "The shared interface can become overgeneralized when leaves and containers differ greatly.",
        "Builder poate crea arbori Composite; Iterator îi traversează, Visitor aplică operații, iar Flyweight poate partaja frunze.",
        "Builder can create Composite trees; Iterator traverses them, Visitor applies operations, and Flyweight can share leaves."),
    "Decorator": A(
        "decorator", "Wrapper",
        "Component; Concrete Component; Base Decorator; Concrete Decorators; Client",
        "Extinde obiecte fără subclase, adaugă sau elimină responsabilități la rulare și compune comportamente.",
        "Extends objects without subclasses, adds or removes responsibilities at runtime, and composes behaviors.",
        "Ordinea wrapperelor contează, iar stivele de obiecte mici pot fi greu de configurat și depanat.",
        "Wrapper order matters, and stacks of small objects can be hard to configure and debug.",
        "Păstrează interfața, spre deosebire de Adapter; seamănă structural cu Proxy, dar scopul este extinderea comportamentului, nu controlul accesului.",
        "Preserves the interface unlike Adapter; resembles Proxy structurally, but its goal is behavior extension rather than access control."),
    "Facade": A(
        "facade", "",
        "Facade; Additional Facade; Complex Subsystem; Client",
        "Izolează clientul de complexitatea subsistemului și oferă un punct simplu pentru fluxurile frecvente.",
        "Isolates clients from subsystem complexity and offers a simple entry point for common workflows.",
        "Poate deveni un God Object dacă adună logică fără legătură sau ascunde prea mult din subsistem.",
        "Can become a God Object if it gathers unrelated logic or hides too much of the subsystem.",
        "Facade oferă o interfață nouă pentru un subsistem; Adapter face utilizabilă o interfață existentă. Abstract Factory poate ascunde doar crearea subsistemului.",
        "Facade offers a new subsystem interface; Adapter makes an existing interface usable. Abstract Factory may hide only subsystem creation."),
    "Flyweight": A(
        "flyweight", "Cache",
        "Flyweight; Context; Flyweight Factory; Client",
        "Poate reduce masiv memoria când multe obiecte repetă aceeași stare intrinsecă.",
        "Can greatly reduce memory when many objects repeat the same intrinsic state.",
        "Schimbă memorie pe calcule CPU, separă starea în mod mai greu de înțeles și merită doar după măsurare.",
        "Trades memory for CPU work, makes state separation harder to understand, and is justified only after measurement.",
        "Poate partaja frunze Composite; spre deosebire de Singleton, fabrica Flyweight gestionează de regulă mai multe valori partajate.",
        "Can share Composite leaves; unlike Singleton, a Flyweight factory usually manages multiple shared values."),
    "Proxy": A(
        "proxy", "",
        "Service Interface; Real Service; Proxy; Client",
        "Controlează transparent ciclul de viață și accesul și poate adăuga lazy loading, cache, autorizare sau acces remote.",
        "Transparently controls lifecycle and access, adding lazy loading, caching, authorization, or remote access.",
        "Introduce o clasă intermediară și poate ascunde latența sau indisponibilitatea serviciului real.",
        "Introduces an intermediary class and may hide latency or unavailability of the real service.",
        "Are aceeași interfață ca serviciul, asemenea Decorator, dar gestionează accesul; Facade prezintă o interfață simplificată unui subsistem.",
        "Shares the service interface like Decorator but manages access; Facade presents a simplified subsystem interface."),
    "Chain of Responsibility": A(
        "chain-of-responsibility", "CoR; Chain of Command",
        "Handler; Base Handler; Concrete Handlers; Client",
        "Controlează ordinea procesării, decuplează expeditorul și permite adăugarea de handler-e fără schimbarea clientului.",
        "Controls processing order, decouples sender from receivers, and adds handlers without changing clients.",
        "O cerere poate rămâne neprocesată, iar traseul dinamic poate îngreuna urmărirea execuției.",
        "A request may remain unhandled, and dynamic routing can make execution harder to trace.",
        "Este una dintre soluțiile pentru conectarea expeditorilor și receptorilor, alături de Command, Mediator și Observer; poate urma părinții unui Composite.",
        "One of several sender/receiver solutions alongside Command, Mediator, and Observer; it can follow parent links in a Composite."),
    "Command": A(
        "command", "Action; Transaction",
        "Sender/Invoker; Command; Concrete Command; Receiver; Client",
        "Decuplează invocarea de executare și permite undo/redo, cozi, programare, logare și macrocomenzi.",
        "Decouples invocation from execution and enables undo/redo, queues, scheduling, logging, and macros.",
        "Adaugă un strat de obiecte între expeditor și receptor și poate crește numărul de clase.",
        "Adds an object layer between sender and receiver and can increase class count.",
        "Memento poate păstra starea pentru undo; Composite poate forma macrocomenzi; Prototype poate copia comenzi în istoric.",
        "Memento can preserve state for undo; Composite can form macro commands; Prototype can copy commands into history."),
    "Iterator": A(
        "iterator", "",
        "Iterator; Concrete Iterator; Collection; Concrete Collection; Client",
        "Extrage traversarea, reduce duplicarea și permite mai multe parcurgeri simultane fără expunerea colecției.",
        "Extracts traversal, reduces duplication, and allows multiple simultaneous traversals without exposing the collection.",
        "Poate fi excesiv pentru colecții simple și uneori este mai lent decât o traversare specializată.",
        "Can be excessive for simple collections and may be slower than specialized traversal.",
        "Traversează frecvent arbori Composite; Visitor poate aplica o operație fiecărui element vizitat.",
        "Often traverses Composite trees; Visitor can apply an operation to each visited element."),
    "Mediator": A(
        "mediator", "Intermediary; Controller",
        "Mediator; Concrete Mediator; Components",
        "Centralizează comunicarea, reduce cuplarea și permite reutilizarea independentă a componentelor.",
        "Centralizes communication, reduces coupling, and makes components easier to reuse independently.",
        "Mediatorul poate evolua într-un God Object cu prea multe reguli de coordonare.",
        "The mediator can evolve into a God Object with too many coordination rules.",
        "Centralizează legături many-to-many; Observer distribuie notificări, iar Facade simplifică accesul din exterior fără a controla neapărat comunicarea internă.",
        "Centralizes many-to-many links; Observer broadcasts notifications, while Facade simplifies outside access without necessarily controlling internal communication."),
    "Memento": A(
        "memento", "Snapshot",
        "Originator; Memento; Caretaker",
        "Creează snapshot-uri fără încălcarea încapsulării și lasă istoricul în grija caretaker-ului.",
        "Creates snapshots without breaking encapsulation and delegates history management to the caretaker.",
        "Snapshot-urile pot consuma multă memorie, iar metadatele dinamice pot face întreținerea dificilă.",
        "Snapshots can consume substantial memory, and changing object structure can complicate maintenance.",
        "Command folosește adesea Memento pentru undo; Prototype copiază obiecte pentru utilizare, nu doar stare opacă pentru restaurare.",
        "Command often uses Memento for undo; Prototype copies usable objects rather than opaque state for restoration."),
    "Observer": A(
        "observer", "Event-Subscriber; Listener",
        "Publisher; Subscriber; Concrete Subscribers; Client",
        "Respectă Open/Closed pentru noi abonați și permite abonarea sau dezabonarea dinamică.",
        "Supports Open/Closed for new subscribers and allows dynamic subscription and removal.",
        "Ordinea notificărilor este greu de garantat, iar lanțurile de evenimente pot fi dificil de urmărit.",
        "Notification order is hard to guarantee, and event chains can be difficult to trace.",
        "Leagă un publisher de mulți abonați; Mediator coordonează colegi, iar Chain of Responsibility trimite cererea pe un traseu secvențial.",
        "Links one publisher to many subscribers; Mediator coordinates peers, while Chain of Responsibility routes a request sequentially."),
    "State": A(
        "state", "",
        "Context; State; Concrete States",
        "Izolează comportamentul dependent de stare, elimină condiții mari și face tranzițiile explicite.",
        "Isolates state-dependent behavior, removes large conditionals, and makes transitions explicit.",
        "Poate fi excesiv pentru puține stări sau tranziții rare și mărește numărul de clase.",
        "Can be excessive for a few states or rare transitions and increases the class count.",
        "Are structură apropiată de Strategy, dar stările cunosc adesea tranzițiile, în timp ce strategiile sunt alese de client sau context.",
        "Structurally resembles Strategy, but states often know transitions, while strategies are chosen by the client or context."),
    "Strategy": A(
        "strategy", "",
        "Context; Strategy; Concrete Strategies; Client",
        "Schimbă algoritmii la rulare, izolează variantele și înlocuiește condiționalele prin compoziție.",
        "Swaps algorithms at runtime, isolates variants, and replaces conditionals with composition.",
        "Clientul trebuie să înțeleagă diferențele dintre strategii, iar pentru puține variante simple poate adăuga obiecte inutile.",
        "Clients must understand strategy differences, and a few simple variants may not justify extra objects.",
        "Folosește compoziție, pe când Template Method variază pași prin moștenire; State seamănă structural, dar urmărește tranziții de stare.",
        "Uses composition, while Template Method varies steps through inheritance; State looks similar but models state transitions."),
    "Template Method": A(
        "template-method", "",
        "Abstract Class; Template Method; Primitive Operations; Hooks; Concrete Classes",
        "Reutilizează scheletul algoritmului, elimină duplicarea și oferă puncte controlate de extensie.",
        "Reuses the algorithm skeleton, removes duplication, and offers controlled extension points.",
        "Moștenirea poate limita flexibilitatea, iar o subclasă poate încălca LSP dacă schimbă pașii în mod incompatibil.",
        "Inheritance can limit flexibility, and a subclass may violate LSP by changing steps incompatibly.",
        "Factory Method apare frecvent ca pas; Strategy schimbă întregul algoritm prin compoziție, Template Method doar anumiți pași prin moștenire.",
        "Factory Method often appears as a step; Strategy swaps an entire algorithm by composition, while Template Method varies selected steps through inheritance."),
    "Visitor": A(
        "visitor", "",
        "Visitor; Concrete Visitors; Element; Concrete Elements; Client",
        "Adaugă operații peste o structură stabilă, grupează logica în vizitatori și poate acumula stare în timpul traversării.",
        "Adds operations over a stable structure, groups logic in visitors, and can accumulate traversal state.",
        "Un nou tip de element cere schimbarea tuturor vizitatorilor și poate necesita expunerea unor detalii ale elementelor.",
        "A new element type changes every visitor and may require exposing element details.",
        "Poate opera peste Composite și fi alimentat de Iterator; este preferabil când operațiile se schimbă mai des decât ierarhia de elemente.",
        "Can operate over Composite and be driven by Iterator; it fits when operations change more often than the element hierarchy."),
    "Interpreter": A(
        "", "GoF pattern; not in the Refactoring.Guru public catalog",
        "Expression; Terminal Expression; Nonterminal Expression; Context; Client",
        "Modelează o gramatică mică prin obiecte compozabile și face regulile ușor de evaluat și extins.",
        "Models a small grammar with composable objects and makes rules easy to evaluate and extend.",
        "Nu scalează bine pentru gramatici mari, ambigue sau cu cerințe serioase de performanță.",
        "Does not scale well to large, ambiguous grammars or demanding performance requirements.",
        "Folosește adesea Composite pentru arborele sintactic și Visitor pentru operații asupra expresiilor.",
        "Often uses Composite for the syntax tree and Visitor for operations over expressions.",
        on_site=False),
}


def G(scope, ro_varies, en_varies, ro_collab, en_collab, ro_impl, en_impl,
      ro_use, en_use):
    return {
        "scope": scope,
        "ro_varies": ro_varies, "en_varies": en_varies,
        "ro_collab": ro_collab, "en_collab": en_collab,
        "ro_impl": ro_impl, "en_impl": en_impl,
        "ro_use": ro_use, "en_use": en_use,
    }


# Original study notes derived from the organizational scheme and recurring
# chapter template in the GoF book. They summarize concepts instead of
# reproducing the book's prose, diagrams, or source code.
GOF_NOTES = {
    "Abstract Factory": G(
        "object", "familiile de produse create", "families of product objects",
        "Clientul cere produse numai prin fabrica abstractă; fabrica concretă menține familia coerentă.",
        "The client requests products only through the abstract factory; the concrete factory keeps the family coherent.",
        "Folosește de regulă câte o instanță de fabrică per familie și ascunde complet constructorii concreți.",
        "Usually keep one factory instance per family and hide concrete constructors completely.",
        "Kituri UI multiplatformă, drivere pentru baze de date sau familii de formate compatibile.",
        "Cross-platform UI kits, database drivers, or compatible format families."),
    "Builder": G(
        "object", "modul în care este construit un obiect compus", "how a composite object is constructed",
        "Directorul ordonează pașii, builder-ul îi execută, iar clientul preia produsul final.",
        "The director orders the steps, the builder performs them, and the client retrieves the finished product.",
        "Definește pași stabili, permite no-op pentru pași opționali și resetează builder-ul între rezultate.",
        "Define stable steps, allow no-op optional steps, and reset the builder between products.",
        "Generatoare de documente, parsere care construiesc arbori și configuratoare de obiecte complexe.",
        "Document generators, parsers that build trees, and complex-object configurators."),
    "Factory Method": G(
        "class", "subclasa obiectului instanțiat", "the subclass of the object being instantiated",
        "Clasa de bază execută algoritmul și apelează metoda-fabrică; subclasa decide produsul concret.",
        "The base class runs the algorithm and calls the factory method; the subclass chooses the concrete product.",
        "Păstrează metoda de creare mică și întoarce o abstracție; evită ramificații de tip în client.",
        "Keep the creation method small and return an abstraction; avoid type branches in the client.",
        "Hook-uri de extensie în framework-uri, creatori de documente și conectoare configurabile.",
        "Framework extension hooks, document creators, and configurable connectors."),
    "Prototype": G(
        "object", "clasa obiectului instanțiat", "the class of the object being instantiated",
        "Clientul cere clonarea unui prototip, eventual găsit într-un registru, apoi personalizează copia.",
        "The client asks a prototype, possibly from a registry, to clone itself and then customizes the copy.",
        "Definește explicit copierea superficială versus profundă și tratează identitatea, ciclurile și resursele externe.",
        "Define shallow versus deep copying explicitly and handle identity, cycles, and external resources.",
        "Editoare grafice care clonează forme, șabloane preconfigurate și obiecte costisitor de inițializat.",
        "Graphic editors that clone shapes, preconfigured templates, and expensive-to-initialize objects."),
    "Singleton": G(
        "object", "instanța unică a unei clase", "the sole instance of a class",
        "Clasa controlează crearea și publică un punct de acces la aceeași instanță.",
        "The class controls construction and exposes an access point to the same instance.",
        "Protejează inițializarea în concurență și preferă injectarea dependenței când globalitatea nu este esențială.",
        "Protect concurrent initialization and prefer dependency injection when global identity is not essential.",
        "Registre de servicii sau coordonatori de proces; în aplicații moderne se folosește cu prudență.",
        "Service registries or process coordinators; used cautiously in modern applications."),
    "Adapter": G(
        "class-and-object", "interfața prin care este accesat un obiect", "the interface through which an object is accessed",
        "Adapterul traduce cererile clientului în operațiile adaptee-ului și convertește datele când este necesar.",
        "The adapter translates client requests into adaptee operations and converts data when needed.",
        "Preferă compoziția pentru flexibilitate; varianta prin moștenire este posibilă doar când limbajul și ierarhia o permit.",
        "Prefer composition for flexibility; the inheritance form works only when the language and hierarchy permit it.",
        "Wrappere pentru API-uri legacy, gateway-uri către furnizori externi și convertoare de formate.",
        "Legacy API wrappers, third-party gateways, and format converters."),
    "Bridge": G(
        "object", "implementarea unei abstracții", "the implementation of an abstraction",
        "Abstracția deleagă implementorului, iar cele două ierarhii pot evolua fără produs cartezian de subclase.",
        "The abstraction delegates to the implementor, so both hierarchies evolve without a Cartesian product of subclasses.",
        "Identifică devreme cele două axe de variație și ține interfața implementorului mai primitivă decât abstracția.",
        "Identify the two variation axes early and keep the implementor interface more primitive than the abstraction.",
        "UI multiplatformă, drivere hardware și abstracții de stocare cu backend-uri diferite.",
        "Cross-platform UI, hardware drivers, and storage abstractions with multiple backends."),
    "Composite": G(
        "object", "structura și compoziția unui obiect", "an object's structure and composition",
        "Compozitul transmite operațiile către copii și agregă rezultatele; frunza execută operația direct.",
        "The composite forwards operations to children and combines results; a leaf performs the operation directly.",
        "Alege între o interfață transparentă, comună tuturor, și una sigură, care expune copiii doar compozitelor.",
        "Choose between a transparent shared interface and a safer interface that exposes children only on composites.",
        "Arbori de interfață, sisteme de fișiere, expresii și structuri de document.",
        "UI trees, file systems, expressions, and document structures."),
    "Decorator": G(
        "object", "responsabilitățile unui obiect fără subclasare", "an object's responsibilities without subclassing",
        "Decoratorul păstrează interfața componentei, deleagă obiectului împachetat și adaugă lucru înainte sau după delegare.",
        "The decorator preserves the component interface, delegates to the wrapped object, and adds work around delegation.",
        "Păstrează decoratorii mici și ordinea explicită; evită configurări greu de citit cu prea multe straturi.",
        "Keep decorators small and ordering explicit; avoid unreadable configurations with too many layers.",
        "Fluxuri I/O, middleware HTTP și funcții adăugate dinamic componentelor UI.",
        "I/O streams, HTTP middleware, and dynamically added UI component features."),
    "Facade": G(
        "object", "interfața oferită unui subsistem", "the interface offered by a subsystem",
        "Facade-ul coordonează obiectele subsistemului pentru cazuri uzuale, fără a le interzice clienților accesul avansat.",
        "The facade coordinates subsystem objects for common cases without preventing advanced direct access.",
        "Modelează operații de nivel înalt și păstrează logica de domeniu în subsistem, nu într-o clasă omniscientă.",
        "Model high-level operations and keep domain logic in the subsystem rather than an omniscient class.",
        "Clienți SDK, servicii de aplicație și puncte unice de intrare în biblioteci complexe.",
        "SDK clients, application services, and single entry points to complex libraries."),
    "Flyweight": G(
        "object", "costul de stocare al multor obiecte", "the storage cost of many objects",
        "Fabrica reutilizează starea intrinsecă; clientul sau contextul furnizează starea extrinsecă la fiecare operație.",
        "The factory reuses intrinsic state; the client or context supplies extrinsic state to each operation.",
        "Măsoară memoria înainte, fă obiectele partajate imuabile și definește atent cheia cache-ului.",
        "Measure memory first, make shared objects immutable, and define the cache key carefully.",
        "Cache-uri de glife, stiluri de text, tile-uri și obiecte grafice repetitive în jocuri.",
        "Glyph caches, text styles, tiles, and repetitive game graphics."),
    "Proxy": G(
        "object", "modul și locul în care este accesat un obiect", "how and where an object is accessed",
        "Proxy-ul primește aceeași cerere ca serviciul real, execută controlul necesar și apoi deleagă.",
        "The proxy receives the same request as the real service, performs access work, and then delegates.",
        "Păstrează transparența contractului, dar face latența, erorile remote și politica de cache observabile acolo unde contează.",
        "Preserve the contract while making latency, remote failures, and cache policy visible where they matter.",
        "Lazy loading în ORM, clienți remote, cache-uri și verificări de autorizare.",
        "ORM lazy loading, remote clients, caches, and authorization checks."),
    "Chain of Responsibility": G(
        "object", "obiectul care poate satisface o cerere", "the object that can fulfill a request",
        "Fiecare handler procesează sau transmite cererea următorului; expeditorul nu cunoaște receptorul final.",
        "Each handler processes or forwards the request; the sender does not know the final receiver.",
        "Definește explicit rezultatul când nimeni nu tratează cererea și evită buclele sau lanțurile opace.",
        "Define the outcome when nobody handles the request and prevent cycles or opaque chains.",
        "Middleware web, filtre de evenimente, validări succesive și escaladarea aprobărilor.",
        "Web middleware, event filters, validation pipelines, and approval escalation."),
    "Command": G(
        "object", "momentul și modul în care este executată o cerere", "when and how a request is fulfilled",
        "Invoker-ul declanșează comanda; comanda păstrează receptorul și parametrii și îi cere receptorului să lucreze.",
        "The invoker triggers the command; the command stores receiver and arguments and asks the receiver to work.",
        "Pentru undo, stochează strict starea necesară; separă comenzile idempotente de cele cu efecte ireversibile.",
        "For undo, store only required state; distinguish idempotent commands from irreversible side effects.",
        "Undo/redo în editoare, job queues, macrocomenzi și auditarea operațiilor.",
        "Editor undo/redo, job queues, macro commands, and operation auditing."),
    "Interpreter": G(
        "class", "gramatica și interpretarea unui limbaj", "a language's grammar and interpretation",
        "Expresiile formează un arbore; fiecare nod interpretează contextul și combină rezultatele copiilor.",
        "Expressions form a tree; each node interprets the context and combines child results.",
        "Limitează-l la gramatici mici; pentru limbaje serioase folosește parser generators sau un AST separat de evaluare.",
        "Limit it to small grammars; for serious languages use parser generators or an AST separated from evaluation.",
        "Filtre de căutare, reguli de autorizare, expresii de configurare și DSL-uri mici.",
        "Search filters, authorization rules, configuration expressions, and small DSLs."),
    "Iterator": G(
        "object", "accesul și traversarea elementelor unui agregat", "access to and traversal of aggregate elements",
        "Colecția creează iteratorul; iteratorul păstrează poziția și returnează elementele fără a expune reprezentarea.",
        "The collection creates the iterator; the iterator tracks position and returns elements without exposing representation.",
        "În Python preferă protocolul __iter__/__next__ și generatoare; definește politica pentru modificări în timpul traversării.",
        "In Python prefer __iter__/__next__ and generators; define behavior for mutation during traversal.",
        "Colecțiile Python, traversări de arbori și paginare peste rezultate remote.",
        "Python collections, tree traversals, and pagination over remote results."),
    "Mediator": G(
        "object", "cum și care obiecte interacționează", "how and which objects interact",
        "Componentele notifică mediatorul, iar mediatorul decide ce alte componente trebuie actualizate.",
        "Components notify the mediator, and the mediator decides which other components must be updated.",
        "Folosește mesaje sau evenimente explicite și împarte mediatorul când devine un centru de reguli fără coeziune.",
        "Use explicit messages or events and split the mediator when it becomes an incoherent rule center.",
        "Controlere de dialog, coordonatori de workflow și hub-uri de colaborare între componente.",
        "Dialog controllers, workflow coordinators, and component collaboration hubs."),
    "Memento": G(
        "object", "ce stare privată este păstrată extern și când", "what private state is stored externally and when",
        "Originatorul creează și restaurează memento-ul; caretaker-ul îl păstrează fără a-i inspecta conținutul.",
        "The originator creates and restores the memento; the caretaker stores it without inspecting its contents.",
        "Folosește snapshot-uri diferențiale sau limite de istoric pentru stare mare și păstrează versiunea formatului.",
        "Use differential snapshots or history limits for large state and version the snapshot format.",
        "Istoric în editoare, checkpoint-uri de joc și rollback local al unei operații.",
        "Editor history, game checkpoints, and local operation rollback."),
    "Observer": G(
        "object", "numărul dependenților și mecanismul lor de actualizare", "the number of dependents and how they stay updated",
        "Subiectul gestionează abonații și îi notifică; observatorii cer sau primesc datele schimbate.",
        "The subject manages subscribers and notifies them; observers pull or receive changed data.",
        "Definește push versus pull, ordinea, erorile și dezabonarea pentru a preveni referințe rămase în memorie.",
        "Define push versus pull, ordering, errors, and unsubscription to prevent retained references.",
        "Evenimente GUI, model-view, notificări de domeniu și fluxuri publish-subscribe.",
        "GUI events, model-view synchronization, domain notifications, and publish-subscribe flows."),
    "State": G(
        "object", "stările și tranzițiile unui obiect", "an object's states and transitions",
        "Contextul deleagă stării curente; o stare sau contextul selectează următoarea stare după eveniment.",
        "The context delegates to the current state; a state or the context selects the next state after an event.",
        "Centralizează tabelul de tranziții când fluxul este complex și tratează explicit tranzițiile invalide.",
        "Centralize the transition table for complex flows and handle invalid transitions explicitly.",
        "Conexiuni de rețea, comenzi comerciale, playere media și workflow-uri cu stări.",
        "Network connections, commerce orders, media players, and stateful workflows."),
    "Strategy": G(
        "object", "algoritmul utilizat", "the algorithm being used",
        "Contextul deleagă unei strategii interschimbabile; clientul sau configurația selectează varianta potrivită.",
        "The context delegates to an interchangeable strategy; the client or configuration selects the variant.",
        "Păstrează contractul și datele de intrare uniforme; evită ca strategia să depindă excesiv de internals-ul contextului.",
        "Keep the contract and inputs uniform; avoid excessive dependence on context internals.",
        "Calcul de preț, rutare, compresie, validare și selecția unui algoritm de sortare.",
        "Pricing, routing, compression, validation, and sorting algorithm selection."),
    "Template Method": G(
        "class", "anumiți pași ai unui algoritm", "selected steps of an algorithm",
        "Operația șablon fixează ordinea și apelează operații primitive sau hook-uri implementate de subclase.",
        "The template operation fixes the order and calls primitive operations or hooks implemented by subclasses.",
        "Fă metoda șablon finală prin convenție sau mecanismul limbajului și documentează hook-urile obligatorii versus opționale.",
        "Make the template method final by convention or language support and document mandatory versus optional hooks.",
        "Cicluri de viață în framework-uri, pipeline-uri de import și șabloane de test setup/teardown.",
        "Framework lifecycles, import pipelines, and test setup/teardown templates."),
    "Visitor": G(
        "object", "operațiile aplicate obiectelor fără schimbarea claselor lor", "operations applied to objects without changing their classes",
        "Elementul face double dispatch către metoda vizitatorului specifică tipului său; vizitatorul execută operația.",
        "The element double-dispatches to the visitor method for its type; the visitor performs the operation.",
        "Folosește-l când tipurile de elemente sunt stabile; în Python, dispatch-ul poate fi realizat și cu singledispatch sau pattern matching.",
        "Use it when element types are stable; in Python dispatch can also use singledispatch or pattern matching.",
        "Compilatoare și AST-uri, exportatori de documente și analizoare statice.",
        "Compilers and ASTs, document exporters, and static analyzers."),
}


TEXT = {
    "ro": {
        "title": "Design Patterns și principiile SOLID",
        "subtitle": "Ghid practic - 23 GoF, SOLID și concordanță cu sursele canonice",
        "edition": "Ediția în limba română",
        "intro": "Cum se folosește ghidul",
        "intro_body": "Acest material este construit pentru studiu, recapitulare și pregătire pentru interviuri. Fiecare capitol pornește pe pagină nouă și combină fișa canonică GoF - intenție, motivație, aplicabilitate, structură, participanți, colaborări, consecințe și implementare - cu explicații moderne, UML și Python.",
        "note": "Important: un design pattern nu este o rețetă obligatorie. El este un vocabular pentru o problemă recurentă. Începe cu problema, măsoară costul complexității și aplică pattern-ul numai dacă face designul mai clar.",
        "source_scope": "Audit comparativ (26 octombrie 2026): cartea GoF furnizată conține 23 de pattern-uri și le clasifică după scop și domeniu; catalogul public Refactoring.Guru conține 22 și nu listează Interpreter. Ghidul urmează ordinea canonică GoF, păstrează observațiile Refactoring.Guru și tratează SOLID separat, deoarece principiile SOLID nu fac parte din carte. Textul, diagramele și codul sunt explicații originale, nu reproduceri ale surselor.",
        "contents": "Cuprins",
        "definition": "Definiție",
        "purpose": "Scop",
        "problem": "Problema rezolvată",
        "real": "Exemplu din viața reală",
        "when": "Când îl folosim",
        "avoid": "Când îl evităm / capcane",
        "catalog_alignment": "Aliniere cu catalogul Refactoring.Guru",
        "status": "Statut în catalog",
        "included": "Inclus în catalogul public Refactoring.Guru",
        "supplement": "Supliment GoF - nu apare în catalogul public Refactoring.Guru",
        "aliases": "Denumiri alternative",
        "structure": "Participanți structurali",
        "benefits": "Avantaje",
        "tradeoffs": "Dezavantaje și compromisuri",
        "relations": "Relații cu alte pattern-uri",
        "reference": "Referință pentru aliniere",
        "gof_alignment": "Concordanță cu structura GoF",
        "scope": "Domeniu GoF",
        "scope_values": {"class": "clasă", "object": "obiect", "class-and-object": "clasă și obiect"},
        "varies": "Aspect care poate varia independent",
        "collaborations": "Colaborări",
        "implementation": "Observații de implementare",
        "known_uses": "Utilizări reprezentative",
        "gof_matrix": "Clasificarea canonică: scop și domeniu",
        "uml": "Diagramă UML simplificată",
        "uml_note": "Săgețile arată colaborarea, implementarea sau proprietatea; etichetele explică relația relevantă pentru pattern.",
        "code": "Exemplu Python",
        "walk": "Cum funcționează exemplul",
        "questions": "Întrebări de verificare",
        "qitems": ["Care este partea stabilă și care este partea variabilă?", "Ce dependență este eliminată sau inversată?", "Ce cost de complexitate introduce această soluție?"],
        "summary": "Hartă de recapitulare",
        "summary_body": "Alege pattern-ul după forța care se schimbă, nu după asemănarea superficială a codului. Pattern-urile creaționale controlează instanțierea, cele structurale controlează compunerea, iar cele comportamentale controlează colaborarea și fluxul. SOLID oferă criterii pentru limite, contracte și dependențe.",
        "refs": "Lecturi recomandate",
        "refs_body": "Design Patterns: Elements of Reusable Object-Oriented Software - Erich Gamma, Richard Helm, Ralph Johnson și John Vlissides (ediția PDF furnizată, analizată la 26 octombrie 2026); Refactoring.Guru Design Patterns (https://refactoring.guru/design-patterns), consultat la 26 octombrie 2026; Agile Software Development, Principles, Patterns, and Practices - Robert C. Martin; documentația oficială Python.",
        "group": {"Creational":"Pattern-uri creaționale", "Structural":"Pattern-uri structurale", "Behavioral":"Pattern-uri comportamentale", "SOLID":"Principiile SOLID"},
        "page": "Pagina",
    },
    "en": {
        "title": "Design Patterns and SOLID Principles",
        "subtitle": "A practical guide - 23 GoF patterns, SOLID, and canonical-source concordance",
        "edition": "English edition",
        "intro": "How to use this guide",
        "intro_body": "This guide is designed for learning, revision, and interview preparation. Every chapter starts on a new page and combines the canonical GoF template - intent, motivation, applicability, structure, participants, collaborations, consequences, and implementation - with modern explanations, UML, and Python.",
        "note": "Important: a design pattern is not a mandatory recipe. It is vocabulary for a recurring problem. Start from the problem, measure the cost of added complexity, and apply a pattern only when it makes the design clearer.",
        "source_scope": "Comparative audit (October 26, 2026): the supplied GoF book contains 23 patterns and classifies them by purpose and scope; the public Refactoring.Guru catalog contains 22 and does not list Interpreter. The guide now follows canonical GoF order, retains useful Refactoring.Guru notes, and treats SOLID separately because SOLID is not part of the book. Text, diagrams, and code are original explanations rather than reproductions of either source.",
        "contents": "Contents",
        "definition": "Definition",
        "purpose": "Purpose",
        "problem": "Problem it solves",
        "real": "Real-life analogy",
        "when": "When to use it",
        "avoid": "When to avoid it / pitfalls",
        "catalog_alignment": "Refactoring.Guru catalog alignment",
        "status": "Catalog status",
        "included": "Included in the public Refactoring.Guru catalog",
        "supplement": "GoF supplement - not listed in the public Refactoring.Guru catalog",
        "aliases": "Also known as",
        "structure": "Structural participants",
        "benefits": "Benefits",
        "tradeoffs": "Drawbacks and trade-offs",
        "relations": "Relations with other patterns",
        "reference": "Alignment reference",
        "gof_alignment": "GoF structure concordance",
        "scope": "GoF scope",
        "scope_values": {"class": "class", "object": "object", "class-and-object": "class and object"},
        "varies": "Aspect that can vary independently",
        "collaborations": "Collaborations",
        "implementation": "Implementation notes",
        "known_uses": "Representative uses",
        "gof_matrix": "Canonical classification: purpose and scope",
        "uml": "Simplified UML diagram",
        "uml_note": "Arrows show collaboration, implementation, or ownership; labels explain the relationship relevant to the pattern.",
        "code": "Python example",
        "walk": "How the example works",
        "questions": "Review questions",
        "qitems": ["Which part is stable and which part varies?", "Which dependency is removed or inverted?", "What complexity cost does this solution introduce?"],
        "summary": "Revision map",
        "summary_body": "Choose a pattern by the force that changes, not by superficial code similarity. Creational patterns control instantiation, structural patterns control composition, and behavioral patterns control collaboration and flow. SOLID provides criteria for boundaries, contracts, and dependencies.",
        "refs": "Recommended reading",
        "refs_body": "Design Patterns: Elements of Reusable Object-Oriented Software - Erich Gamma, Richard Helm, Ralph Johnson, and John Vlissides (supplied PDF edition, analyzed October 26, 2026); Refactoring.Guru Design Patterns (https://refactoring.guru/design-patterns), accessed October 26, 2026; Agile Software Development, Principles, Patterns, and Practices - Robert C. Martin; official Python documentation.",
        "group": {"Creational":"Creational patterns", "Structural":"Structural patterns", "Behavioral":"Behavioral patterns", "SOLID":"SOLID principles"},
        "page": "Page",
    },
}


class UMLDiagram(Flowable):
    def __init__(self, nodes, edges, width=170*mm, height=70*mm):
        super().__init__()
        self.nodes, self.edges = nodes, edges
        self.width, self.height = width, height

    def wrap(self, availWidth, availHeight):
        return min(self.width, availWidth), self.height

    def draw(self):
        c = self.canv
        n = len(self.nodes)
        cols = 3 if n > 3 else n
        rows = (n + cols - 1) // cols
        gap_x, gap_y = 8*mm, 13*mm
        box_w = (self.width - gap_x*(cols-1)) / cols
        box_h = 18*mm
        coords = []
        for i, label in enumerate(self.nodes):
            row, col = divmod(i, cols)
            x = col * (box_w + gap_x)
            y = self.height - (row + 1) * box_h - row * gap_y - 4*mm
            coords.append((x, y, box_w, box_h))
        c.setStrokeColor(MUTED)
        c.setFillColor(MUTED)
        c.setFont("Arial", 6.7)
        edge_labels = []
        for a, b, relation in self.edges:
            if a >= len(coords) or b >= len(coords):
                continue
            ax, ay, aw, ah = coords[a]
            bx, by, bw, bh = coords[b]
            x1, y1 = ax+aw/2, ay+ah/2
            x2, y2 = bx+bw/2, by+bh/2
            # Shift to box boundaries approximately.
            dx, dy = x2-x1, y2-y1
            if abs(dx) >= abs(dy):
                x1 += (aw/2) * (1 if dx > 0 else -1)
                x2 -= (bw/2) * (1 if dx > 0 else -1)
            else:
                y1 += (ah/2) * (1 if dy > 0 else -1)
                y2 -= (bh/2) * (1 if dy > 0 else -1)
            c.line(x1, y1, x2, y2)
            angle_len = 4
            import math
            angle = math.atan2(y2-y1, x2-x1)
            for delta in (2.55, -2.55):
                c.line(x2, y2, x2 + angle_len*math.cos(angle+delta), y2 + angle_len*math.sin(angle+delta))
            mx, my = (x1+x2)/2, (y1+y2)/2
            # Avoid placing a relationship label on top of a third class box.
            overlaps_node = any(x <= mx <= x+w and y <= my <= y+h for x, y, w, h in coords)
            if not overlaps_node:
                edge_labels.append((mx, my, relation))
        # Paint nodes over relationship lines so arrows never cross class names.
        c.setStrokeColor(BLUE)
        c.setFillColor(PALE)
        c.setLineWidth(1)
        for x, y, w, h in coords:
            c.roundRect(x, y, w, h, 2*mm, fill=1, stroke=1)
        c.setFillColor(INK)
        c.setFont("Arial-Bold", 8)
        for (x, y, w, h), label in zip(coords, self.nodes):
            lines = label.split("\n")
            start = y + h/2 + (len(lines)-1)*4
            for j, line in enumerate(lines):
                c.drawCentredString(x+w/2, start-j*9, line[:42])
        # Relationship labels remain on top, with a small white halo.
        c.setFont("Arial", 6.7)
        for mx, my, relation in edge_labels:
            c.setFillColor(colors.white)
            tw = c.stringWidth(relation, "Arial", 6.7) + 3
            c.rect(mx-tw/2, my-4, tw, 9, fill=1, stroke=0)
            c.setFillColor(MUTED)
            c.drawCentredString(mx, my-1, relation)


class NumberedDocTemplate(BaseDocTemplate):
    def __init__(self, filename, lang, **kwargs):
        self.edition_lang = lang
        self.chapter_number = 0
        super().__init__(filename, **kwargs)
        frame = Frame(19*mm, 18*mm, PAGE_W-38*mm, PAGE_H-34*mm, id="normal")
        self.addPageTemplates(PageTemplate(id="main", frames=frame, onPage=self._decorate))

    def _decorate(self, canvas, doc):
        if doc.page == 1:
            return
        t = TEXT[self.edition_lang]
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#D9E4EA"))
        canvas.line(19*mm, 14*mm, PAGE_W-19*mm, 14*mm)
        canvas.setFont("Arial", 8)
        canvas.setFillColor(MUTED)
        canvas.drawString(19*mm, 9*mm, t["title"])
        canvas.drawRightString(PAGE_W-19*mm, 9*mm, f'{t["page"]} {doc.page}')
        canvas.restoreState()

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph):
            style = flowable.style.name
            if style == "ChapterTitle":
                text = flowable.getPlainText()
                key = "ch-" + re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
                self.canv.bookmarkPage(key)
                self.canv.addOutlineEntry(text, key, level=0, closed=False)
                self.notify("TOCEntry", (0, text, self.page, key))


def make_styles():
    styles = getSampleStyleSheet()
    return {
        "cover_title": ParagraphStyle("CoverTitle", fontName="Arial-Bold", fontSize=30, leading=34, textColor=colors.white, alignment=TA_LEFT, spaceAfter=8*mm),
        "cover_sub": ParagraphStyle("CoverSub", fontName="Arial", fontSize=14, leading=20, textColor=colors.HexColor("#DCECF2")),
        "chapter": ParagraphStyle("ChapterTitle", fontName="Arial-Bold", fontSize=24, leading=29, textColor=NAVY, spaceAfter=5*mm, keepWithNext=True),
        "group": ParagraphStyle("Group", fontName="Arial-Bold", fontSize=9, leading=11, textColor=CYAN, uppercase=True, spaceAfter=2*mm),
        "h2": ParagraphStyle("H2", fontName="Arial-Bold", fontSize=13, leading=16, textColor=BLUE, spaceBefore=4*mm, spaceAfter=2*mm, keepWithNext=True),
        "body": ParagraphStyle("BodyCustom", fontName="Arial", fontSize=10.2, leading=15.2, textColor=INK, spaceAfter=2.5*mm),
        "small": ParagraphStyle("Small", fontName="Arial", fontSize=8.5, leading=12, textColor=MUTED),
        "bullet": ParagraphStyle("BulletCustom", fontName="Arial", fontSize=9.8, leading=14, leftIndent=6*mm, firstLineIndent=-3.5*mm, bulletIndent=1.5*mm, textColor=INK, spaceAfter=1.3*mm),
        "toc_title": ParagraphStyle("TOCTitle", fontName="Arial-Bold", fontSize=25, leading=29, textColor=NAVY, spaceAfter=8*mm),
        "toc": ParagraphStyle("TOC", fontName="Arial", fontSize=10, leading=16, leftIndent=0, firstLineIndent=0, textColor=INK),
        "code": ParagraphStyle("Code", fontName="Courier", fontSize=7.35, leading=9.2, textColor=colors.HexColor("#E8F1F5"), leftIndent=0, rightIndent=0),
        "code_dense": ParagraphStyle("CodeDense", fontName="Courier", fontSize=6.0, leading=6.9, textColor=colors.HexColor("#E8F1F5"), leftIndent=0, rightIndent=0),
        "callout": ParagraphStyle("Callout", fontName="Arial", fontSize=10, leading=15, textColor=NAVY, backColor=PALE, borderColor=CYAN, borderWidth=0.7, borderPadding=7, leftIndent=0, rightIndent=0, spaceAfter=4*mm),
    }


def P(text, style):
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return Paragraph(text, style)


def bullets(items, styles):
    return [Paragraph("• " + item, styles["bullet"]) for item in items]


def code_block(code, styles):
    code_style = styles["code_dense"] if len(code.splitlines()) > 32 else styles["code"]
    block = Table([[Preformatted(code, code_style) ]], colWidths=[162*mm])
    block.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), colors.HexColor("#162D3F")),
        ("BOX", (0,0), (-1,-1), 0.7, colors.HexColor("#284B61")),
        ("LEFTPADDING", (0,0), (-1,-1), 8),
        ("RIGHTPADDING", (0,0), (-1,-1), 8),
        ("TOPPADDING", (0,0), (-1,-1), 7),
        ("BOTTOMPADDING", (0,0), (-1,-1), 7),
    ]))
    return block


def comparison_table(lang, styles):
    if lang == "ro":
        rows = [
            ["Dacă întrebarea este...", "Uită-te întâi la..."],
            ["Cum creez fără să cuplez clientul?", "Factory Method / Abstract Factory"],
            ["Cum construiesc în pași?", "Builder"],
            ["Cum adaptez o interfață existentă?", "Adapter"],
            ["Cum adaug comportament în jurul unui obiect?", "Decorator / Proxy"],
            ["Cum aleg un algoritm?", "Strategy"],
            ["Cum reacționează mai mulți abonați?", "Observer"],
            ["Cum modelez tranziții?", "State"],
        ]
    else:
        rows = [
            ["If the question is...", "Look first at..."],
            ["How do I create without coupling the client?", "Factory Method / Abstract Factory"],
            ["How do I build step by step?", "Builder"],
            ["How do I adapt an existing interface?", "Adapter"],
            ["How do I add behavior around an object?", "Decorator / Proxy"],
            ["How do I select an algorithm?", "Strategy"],
            ["How do multiple subscribers react?", "Observer"],
            ["How do I model transitions?", "State"],
        ]
    table = Table([[P(c, styles["small"]) for c in row] for row in rows], colWidths=[92*mm, 70*mm], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), NAVY),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,0), "Arial-Bold"),
        ("GRID", (0,0), (-1,-1), 0.4, colors.HexColor("#C9D8E0")),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("BACKGROUND", (0,1), (-1,-1), colors.white),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, PALE]),
        ("LEFTPADDING", (0,0), (-1,-1), 6), ("RIGHTPADDING", (0,0), (-1,-1), 6),
        ("TOPPADDING", (0,0), (-1,-1), 5), ("BOTTOMPADDING", (0,0), (-1,-1), 5),
    ]))
    return table


def gof_matrix_table(lang, styles):
    if lang == "ro":
        rows = [
            ["Domeniu", "Creaționale", "Structurale", "Comportamentale"],
            ["Clasă", "Factory Method", "Adapter (variantă)", "Interpreter; Template Method"],
            ["Obiect", "Abstract Factory; Builder; Prototype; Singleton",
             "Adapter (variantă); Bridge; Composite; Decorator; Facade; Flyweight; Proxy",
             "Chain of Responsibility; Command; Iterator; Mediator; Memento; Observer; State; Strategy; Visitor"],
        ]
    else:
        rows = [
            ["Scope", "Creational", "Structural", "Behavioral"],
            ["Class", "Factory Method", "Adapter (variant)", "Interpreter; Template Method"],
            ["Object", "Abstract Factory; Builder; Prototype; Singleton",
             "Adapter (variant); Bridge; Composite; Decorator; Facade; Flyweight; Proxy",
             "Chain of Responsibility; Command; Iterator; Mediator; Memento; Observer; State; Strategy; Visitor"],
        ]
    table = Table([[P(c, styles["small"]) for c in row] for row in rows],
                  colWidths=[20*mm, 43*mm, 50*mm, 49*mm], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), NAVY),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,0), "Arial-Bold"),
        ("GRID", (0,0), (-1,-1), 0.4, colors.HexColor("#C9D8E0")),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, PALE]),
        ("LEFTPADDING", (0,0), (-1,-1), 5), ("RIGHTPADDING", (0,0), (-1,-1), 5),
        ("TOPPADDING", (0,0), (-1,-1), 4), ("BOTTOMPADDING", (0,0), (-1,-1), 4),
    ]))
    return table


def gof_notes_table(note, lang, styles, text):
    scope = text["scope_values"][note["scope"]]
    varies = note[f"{lang}_varies"]
    collab = note[f"{lang}_collab"]
    impl = note[f"{lang}_impl"]
    use = note[f"{lang}_use"]
    rows = [
        [text["scope"], scope],
        [text["varies"], varies],
        [text["collaborations"], collab],
        [text["implementation"], impl],
        [text["known_uses"], use],
    ]
    table = Table([[P(c, styles["small"]) for c in row] for row in rows],
                  colWidths=[48*mm, 114*mm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (0,-1), PALE),
        ("FONTNAME", (0,0), (0,-1), "Arial-Bold"),
        ("TEXTCOLOR", (0,0), (0,-1), BLUE),
        ("GRID", (0,0), (-1,-1), 0.35, colors.HexColor("#C9D8E0")),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING", (0,0), (-1,-1), 5), ("RIGHTPADDING", (0,0), (-1,-1), 5),
        ("TOPPADDING", (0,0), (-1,-1), 4), ("BOTTOMPADDING", (0,0), (-1,-1), 4),
    ]))
    return table


def build_pdf(lang: str, filename: str):
    t, s = TEXT[lang], make_styles()
    doc = NumberedDocTemplate(filename, lang, pagesize=A4, rightMargin=19*mm, leftMargin=19*mm, topMargin=18*mm, bottomMargin=18*mm,
                              title=t["title"], author="OpenAI Codex")
    story = []
    # Cover: colored blocks are drawn as a full-page table.
    cover = Table([
        [Paragraph(t["title"], s["cover_title"])],
        [Paragraph(t["subtitle"], s["cover_sub"])],
        [Spacer(1, 105*mm)],
        [Paragraph(t["edition"], ParagraphStyle("Edition", parent=s["cover_sub"], fontName="Arial-Bold", fontSize=11))],
        [Paragraph("Python 3 • UML • GoF book audit • SOLID • Refactoring.Guru", ParagraphStyle("Tags", parent=s["cover_sub"], fontSize=9, textColor=colors.HexColor("#9ED7DF")))],
    ], colWidths=[PAGE_W-38*mm], rowHeights=[45*mm, 27*mm, 105*mm, 12*mm, 10*mm])
    cover.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,-1), NAVY), ("BOX", (0,0), (-1,-1), 0, NAVY), ("LEFTPADDING", (0,0), (-1,-1), 10*mm), ("RIGHTPADDING", (0,0), (-1,-1), 10*mm), ("TOPPADDING", (0,0), (-1,-1), 6*mm), ("VALIGN", (0,0), (-1,-1), "TOP")]))
    story += [cover, PageBreak()]

    story += [Paragraph(t["contents"], s["toc_title"])]
    toc = TableOfContents()
    toc.levelStyles = [s["toc"]]
    story += [toc, PageBreak()]

    story += [Paragraph(t["intro"], s["chapter"]), Paragraph(t["intro_body"], s["body"]),
              Paragraph(t["source_scope"], s["callout"]), Paragraph(t["note"], s["callout"]),
              Spacer(1, 3*mm), comparison_table(lang, s),
              Paragraph(t["gof_matrix"], s["h2"]), gof_matrix_table(lang, s)]

    for idx, e in enumerate(ENTRIES, 1):
        story.append(PageBreak())
        story.append(Paragraph(t["group"][e.group].upper(), s["group"]))
        title = e.ro_title if lang == "ro" else (f"{idx}. {e.name}" if e.group != "SOLID" else e.name)
        if lang == "ro":
            title = f"{idx}. {title}"
        story.append(Paragraph(title, s["chapter"]))
        definition = e.ro_definition if lang == "ro" else e.en_definition
        purpose = e.ro_purpose if lang == "ro" else e.en_purpose
        problem = e.ro_problem if lang == "ro" else e.en_problem
        real = e.ro_real if lang == "ro" else e.en_real
        whens = e.ro_when if lang == "ro" else e.en_when
        avoids = e.ro_avoid if lang == "ro" else e.en_avoid
        walk = e.ro_walk if lang == "ro" else e.en_walk

        story += [Paragraph(t["definition"], s["h2"]), Paragraph(definition, s["body"]),
                  Paragraph(t["purpose"], s["h2"]), Paragraph(purpose, s["body"]),
                  Paragraph(t["problem"], s["h2"]), Paragraph(problem, s["body"]),
                  Paragraph(t["real"], s["h2"]), Paragraph(real, s["callout"]),
                  Paragraph(t["when"], s["h2"])]
        story += bullets(whens, s)
        story += [Paragraph(t["avoid"], s["h2"])] + bullets(avoids, s)
        alignment = RG_ALIGN.get(e.name)
        if alignment:
            status = t["included"] if alignment["on_site"] else t["supplement"]
            aliases = alignment["aliases"] or "-"
            benefit = alignment["ro_benefit"] if lang == "ro" else alignment["en_benefit"]
            tradeoff = alignment["ro_tradeoff"] if lang == "ro" else alignment["en_tradeoff"]
            relation = alignment["ro_relation"] if lang == "ro" else alignment["en_relation"]
            reference = (f"https://refactoring.guru/design-patterns/{alignment['slug']}"
                         if alignment["on_site"] else "https://refactoring.guru/design-patterns")
            story += [
                Paragraph(t["catalog_alignment"], s["h2"]),
                Paragraph(f'<b>{t["status"]}:</b> {status}', s["body"]),
                Paragraph(f'<b>{t["aliases"]}:</b> {aliases}', s["body"]),
                Paragraph(f'<b>{t["structure"]}:</b> {alignment["participants"]}', s["body"]),
                Paragraph(t["benefits"], s["h2"]), Paragraph(benefit, s["body"]),
                Paragraph(t["tradeoffs"], s["h2"]), Paragraph(tradeoff, s["body"]),
                Paragraph(t["relations"], s["h2"]), Paragraph(relation, s["body"]),
                Paragraph(f'{t["reference"]}: {reference}', s["small"]),
            ]
        gof_note = GOF_NOTES.get(e.name)
        if gof_note:
            story += [
                Paragraph(t["gof_alignment"], s["h2"]),
                gof_notes_table(gof_note, lang, s, t),
            ]
        story += [Paragraph(t["uml"], s["h2"]), UMLDiagram(e.nodes, e.edges), Paragraph(t["uml_note"], s["small"]),
                  Paragraph(t["code"], s["h2"]), code_block(e.code, s),
                  Paragraph(t["walk"], s["h2"]), Paragraph(walk, s["body"]),
                  Paragraph(t["questions"], s["h2"])] + bullets(t["qitems"], s)

    story += [PageBreak(), Paragraph(t["summary"], s["chapter"]), Paragraph(t["summary_body"], s["body"]), Spacer(1, 4*mm), comparison_table(lang, s),
              Paragraph(t["refs"], s["h2"]), Paragraph(t["refs_body"], s["body"])]
    doc.multiBuild(story)


if __name__ == "__main__":
    build_pdf("ro", os.path.join(OUT, "design-patterns-solid-romana.pdf"))
    build_pdf("en", os.path.join(OUT, "design-patterns-solid-english.pdf"))
    print(f"Generated {len(ENTRIES)} chapters in two editions at {OUT}")
