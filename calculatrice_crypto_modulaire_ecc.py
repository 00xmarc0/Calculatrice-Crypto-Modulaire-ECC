
import tkinter as tk
from tkinter import ttk, messagebox
from math import gcd, isqrt


# ============================================================
# 1. FONCTIONS GENERALES
# ============================================================

def inv(a, n):
    """Inverse modulaire de a modulo n."""
    if n <= 1:
        raise ValueError("Le modulo doit être supérieur à 1.")

    if gcd(a, n) != 1:
        raise ValueError(
            f"Pas d'inverse modulaire : PGCD({a}, {n}) != 1."
        )

    return pow(a, -1, n)


def is_prime(n):
    """Test simple de primalité."""
    if n < 2:
        return False

    if n in (2, 3):
        return True

    if n % 2 == 0:
        return False

    for i in range(3, isqrt(n) + 1, 2):
        if n % i == 0:
            return False

    return True


def point_name(P):
    """Affichage d'un point ECC."""
    if P is None:
        return "O (point à l'infini)"
    return str(P)


# ============================================================
# 2. FONCTIONS ECC
# ============================================================

def on_curve(P, a, b, p):
    """Vérifie si P appartient à la courbe."""
    if P is None:
        return True

    x, y = P

    return (
        y * y - (x * x * x + a * x + b)
    ) % p == 0


def add(P, Q, a, p):
    """
    Addition de deux points sur une courbe elliptique.

    Courbe : y² = x³ + ax + b (mod p)
    """

    if P is None:
        return Q

    if Q is None:
        return P

    x1, y1 = P
    x2, y2 = Q

    # P + (-P) = O
    if x1 == x2 and (y1 + y2) % p == 0:
        return None

    # Doublement : P + P = 2P
    if P == Q:

        if (2 * y1) % p == 0:
            return None

        lam = (
            (3 * x1 * x1 + a)
            * inv((2 * y1) % p, p)
        ) % p

    # Addition de deux points différents
    else:

        lam = (
            (y2 - y1)
            * inv((x2 - x1) % p, p)
        ) % p

    x3 = (lam * lam - x1 - x2) % p

    y3 = (lam * (x1 - x3) - y1) % p

    return x3, y3


def scalar_mult(k, P, a, p):
    """
    Multiplication scalaire kP avec Double and Add.

    Exemple :
    40P = 32P + 8P
    """

    if k < 0:
        return scalar_mult(-k, (P[0], (-P[1]) % p), a, p)

    if k == 0 or P is None:
        return None, ["0P = O"]

    result = None
    addend = P
    temp = k
    bit_position = 0

    lines = [
        f"Calcul de {k}P avec Double and Add",
        f"Representation binaire : {k} = ({bin(k)[2:]})2",
        "",
        "Initialisation :",
        f"R = O",
        f"Q = P = {point_name(P)}",
        "",
        "Etapes :"
    ]

    while temp > 0:

        bit = temp % 2

        lines.append(
            f"Bit {bit_position} = {bit}"
        )

        if bit == 1:

            old_result = result
            result = add(result, addend, a, p)

            lines.append(
                f"  R = R + {2 ** bit_position}P"
            )

            lines.append(
                f"  {point_name(old_result)} + "
                f"{point_name(addend)} = "
                f"{point_name(result)}"
            )

        if temp > 1:

            old_addend = addend
            addend = add(addend, addend, a, p)

            lines.append(
                f"  Double : {2 ** bit_position}P + "
                f"{2 ** bit_position}P = "
                f"{2 ** (bit_position + 1)}P"
            )

            lines.append(
                f"  Resultat : {point_name(addend)}"
            )

        temp //= 2
        bit_position += 1

        lines.append("")

    lines.append("------------------------------")
    lines.append(f"RESULTAT : {k}P = {point_name(result)}")

    return result, lines


def point_order(P, a, p, limit):
    """Calcule l'ordre du point P."""

    current = None
    lines = [
        "Calcul de l'ordre du point P",
        "",
        f"P = {point_name(P)}",
        "",
        "Calcul successif :"
    ]

    for k in range(1, limit + 1):

        current = add(current, P, a, p)

        lines.append(
            f"{k}P = {point_name(current)}"
        )

        if current is None:
            lines.append("")
            lines.append(f"ORDRE DE P : n = {k}")
            return k, lines

    lines.append("")
    lines.append(
        f"Ordre non trouve dans la limite {limit}."
    )

    return None, lines


def validate_curve(p, a, b):
    """Vérifie les paramètres de la courbe."""

    if not is_prime(p) or p <= 3:
        raise ValueError(
            "p doit etre un nombre premier superieur a 3."
        )

    a %= p
    b %= p

    if (4 * pow(a, 3, p) + 27 * pow(b, 2, p)) % p == 0:
        raise ValueError(
            "Courbe singuliere : choisir une autre courbe."
        )

    return a, b


# ============================================================
# 3. APPLICATION TKINTER
# ============================================================

class App:

    def __init__(self, root):

        self.root = root

        root.title("Calculatrice Cryptographique - RSA & ECC")
        root.geometry("1000x750")
        root.minsize(800, 600)

        ttk.Label(
            root,
            text="CALCULATRICE DE CRYPTOGRAPHIE",
            font=("Segoe UI", 19, "bold")
        ).pack(pady=12)

        ttk.Label(
            root,
            text="RSA | Arithmetique modulaire | Courbes elliptiques",
            font=("Segoe UI", 10)
        ).pack(pady=2)

        self.nb = ttk.Notebook(root)
        self.nb.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=12
        )

        # Option 1 : RSA
        rsa = ttk.Frame(self.nb, padding=14)
        self.nb.add(rsa, text="1. RSA")
        self.build_rsa(rsa)

        # Option 2 : Modulo
        mod = ttk.Frame(self.nb, padding=14)
        self.nb.add(mod, text="2. Calcul modulo n")
        self.build_mod(mod)

        # Option 3 : Ordre ECC
        order = ttk.Frame(self.nb, padding=14)
        self.nb.add(order, text="3. Ordre du point ECC")
        self.build_order(order)

        # Option 4 : Operations ECC
        ecc = ttk.Frame(self.nb, padding=14)
        self.nb.add(ecc, text="4. Operations ECC")
        self.build_ecc(ecc)


    # ========================================================
    # OPTION 1 : RSA
    # ========================================================

    def build_rsa(self, f):

        ttk.Label(
            f,
            text="RSA - Generation des cles, chiffrement et dechiffrement",
            font=("Segoe UI", 13, "bold")
        ).grid(
            row=0, column=0, columnspan=4,
            sticky="w", pady=10
        )

        self.rv = {}

        fields = [
            ("p (premier)", "61"),
            ("q (premier)", "53"),
            ("e (exposant public)", "17"),
            ("Message M", "65")
        ]

        for i, (label, value) in enumerate(fields):

            row = 1 + i // 2
            col = (i % 2) * 2

            self.rv[label] = tk.StringVar(value=value)

            ttk.Label(
                f, text=label + ":"
            ).grid(
                row=row, column=col,
                sticky="w", padx=5, pady=8
            )

            ttk.Entry(
                f,
                textvariable=self.rv[label],
                width=18
            ).grid(
                row=row, column=col + 1,
                sticky="w", padx=5
            )

        ttk.Button(
            f,
            text="Generer les cles, chiffrer et dechiffrer",
            command=self.calc_rsa
        ).grid(
            row=3, column=0,
            columnspan=4, sticky="w", pady=15
        )

        self.rout = tk.Text(
            f,
            height=20,
            wrap="word",
            font=("Consolas", 10)
        )

        self.rout.grid(
            row=4, column=0,
            columnspan=4, sticky="nsew"
        )

        f.columnconfigure(1, weight=1)
        f.columnconfigure(3, weight=1)
        f.rowconfigure(4, weight=1)

        ttk.Label(
            f,
            text="Exemple : p=61, q=53, e=17, M=65"
        ).grid(
            row=5, column=0,
            columnspan=4, sticky="w", pady=8
        )


    def calc_rsa(self):

        try:

            p = int(self.rv["p (premier)"].get())
            q = int(self.rv["q (premier)"].get())
            e = int(self.rv["e (exposant public)"].get())
            M = int(self.rv["Message M"].get())

            if not is_prime(p) or not is_prime(q):
                raise ValueError(
                    "p et q doivent etre des nombres premiers."
                )

            if p == q:
                raise ValueError(
                    "p et q doivent etre differents."
                )

            n = p * q
            phi = (p - 1) * (q - 1)

            if not (1 < e < phi):
                raise ValueError(
                    "e doit etre compris entre 1 et phi(n)."
                )

            if gcd(e, phi) != 1:
                raise ValueError(
                    "e doit etre premier avec phi(n)."
                )

            if not (0 <= M < n):
                raise ValueError(
                    f"Le message doit etre entre 0 et {n - 1}."
                )

            d = inv(e, phi)

            # Chiffrement RSA
            C = pow(M, e, n)

            # Dechiffrement RSA
            M2 = pow(C, d, n)

            lines = [
                "========== PARAMETRES RSA ==========",
                "",
                f"p = {p}",
                f"q = {q}",
                "",
                "1. Calcul de n :",
                f"n = p x q = {p} x {q} = {n}",
                "",
                "2. Calcul de phi(n) :",
                f"phi(n) = (p-1)(q-1) = {phi}",
                "",
                "3. Exposant public :",
                f"e = {e}",
                f"PGCD(e, phi(n)) = {gcd(e, phi)}",
                "",
                "4. Calcul de la cle privee :",
                f"d = e^(-1) mod phi(n)",
                f"d = {d}",
                f"Verification : (e x d) mod phi(n) = {(e*d) % phi}",
                "",
                "========== CLES RSA ==========",
                "",
                f"Cle publique : (e, n) = ({e}, {n})",
                f"Cle privee : (d, n) = ({d}, {n})",
                "",
                "========== CHIFFREMENT ==========",
                "",
                f"Message original M = {M}",
                f"C = M^e mod n",
                f"C = {M}^{e} mod {n}",
                f"Message chiffre C = {C}",
                "",
                "========== DECHIFFREMENT ==========",
                "",
                f"M = C^d mod n",
                f"M = {C}^{d} mod {n}",
                f"Message dechiffre = {M2}",
                "",
                "========== VERIFICATION ==========",
                "",
                f"Message original : {M}",
                f"Message dechiffre : {M2}",
                f"Resultat : {'SUCCES' if M == M2 else 'ECHEC'}",
                "",
                "Remarque : RSA est ici utilise a des fins pedagogiques."
            ]

            self.rout.delete("1.0", "end")
            self.rout.insert("end", "\n".join(lines))

        except Exception as ex:
            messagebox.showerror("Erreur RSA", str(ex))


    # ========================================================
    # OPTION 2 : CALCUL MODULAIRE
    # ========================================================

    def build_mod(self, f):

        ttk.Label(
            f,
            text="Calculatrice modulaire",
            font=("Segoe UI", 13, "bold")
        ).grid(
            row=0, column=0,
            columnspan=2, sticky="w", pady=8
        )

        self.av = tk.StringVar(value="3")
        self.bv = tk.StringVar(value="4")
        self.nv = tk.StringVar(value="11")

        self.op = tk.StringVar(value="Inverse de a")

        fields = [
            ("Valeur a", self.av),
            ("Valeur b", self.bv),
            ("Modulo n", self.nv)
        ]

        for i, (label, var) in enumerate(fields, 1):

            ttk.Label(
                f, text=label + ":"
            ).grid(
                row=i, column=0,
                sticky="w", pady=6
            )

            ttk.Entry(
                f,
                textvariable=var,
                width=22
            ).grid(
                row=i, column=1,
                sticky="w"
            )

        operations = [
            "a mod n",
            "-a mod n",
            "Inverse de a",
            "(a+b) mod n",
            "(a-b) mod n",
            "(a*b) mod n",
            "a / b mod n",
            "a puissance b mod n",
            "PGCD(a,n)",
            "PGCD(a,b)"
        ]

        ttk.Label(
            f, text="Operation:"
        ).grid(
            row=4, column=0,
            sticky="w", pady=6
        )

        ttk.Combobox(
            f,
            textvariable=self.op,
            values=operations,
            state="readonly",
            width=24
        ).grid(
            row=4, column=1,
            sticky="w"
        )

        ttk.Button(
            f,
            text="Calculer",
            command=self.calc_mod
        ).grid(
            row=5, column=0,
            columnspan=2, sticky="w", pady=12
        )

        self.mout = tk.Text(
            f,
            height=15,
            wrap="word",
            font=("Consolas", 10)
        )

        self.mout.grid(
            row=6, column=0,
            columnspan=2, sticky="nsew"
        )

        f.columnconfigure(1, weight=1)
        f.rowconfigure(6, weight=1)


    def calc_mod(self):

        try:

            a = int(self.av.get())
            b = int(self.bv.get())
            n = int(self.nv.get())

            if n <= 0:
                raise ValueError(
                    "n doit etre strictement positif."
                )

            op = self.op.get()

            if op == "a mod n":
                s = f"{a} mod {n} = {a % n}"

            elif op == "-a mod n":
                s = f"-{a} mod {n} = {(-a) % n}"

            elif op == "Inverse de a":

                r = inv(a % n, n)

                s = (
                    f"{a}^(-1) mod {n} = {r}\n\n"
                    f"Verification :\n"
                    f"{a} x {r} mod {n} = {(a*r) % n}"
                )

            elif op == "(a+b) mod n":
                s = f"({a}+{b}) mod {n} = {(a+b) % n}"

            elif op == "(a-b) mod n":
                s = f"({a}-{b}) mod {n} = {(a-b) % n}"

            elif op == "(a*b) mod n":
                s = f"({a} x {b}) mod {n} = {(a*b) % n}"

            elif op == "a / b mod n":

                r = inv(b % n, n)

                s = (
                    f"{a} / {b} mod {n}\n"
                    f"= {a} x {r} mod {n}\n"
                    f"= {(a*r) % n}"
                )

            elif op == "a puissance b mod n":

                if b < 0:
                    raise ValueError(
                        "b doit etre positif ou nul."
                    )

                s = f"{a}^{b} mod {n} = {pow(a, b, n)}"

            elif op == "PGCD(a,n)":
                s = f"PGCD({a}, {n}) = {gcd(a, n)}"

            else:
                s = f"PGCD({a}, {b}) = {gcd(a, b)}"

            self.mout.delete("1.0", "end")
            self.mout.insert("end", s)

        except Exception as ex:
            messagebox.showerror("Erreur modulo", str(ex))


    # ========================================================
    # OPTION 3 : ORDRE DU POINT ECC
    # ========================================================

    def build_order(self, f):

        ttk.Label(
            f,
            text="Ordre d'un point sur une courbe elliptique",
            font=("Segoe UI", 13, "bold")
        ).grid(
            row=0, column=0,
            columnspan=4, sticky="w", pady=8
        )

        ttk.Label(
            f,
            text="Courbe : y² = x³ + ax + b (mod p)"
        ).grid(
            row=1, column=0,
            columnspan=4, sticky="w", pady=5
        )

        self.ov = {}

        fields = [
            ("p", "11"),
            ("a", "1"),
            ("b", "6"),
            ("x de P", "2"),
            ("y de P", "7")
        ]

        for i, (label, value) in enumerate(fields):

            row = 2 + i // 2
            col = (i % 2) * 2

            self.ov[label] = tk.StringVar(value=value)

            ttk.Label(
                f, text=label + ":"
            ).grid(
                row=row, column=col,
                sticky="w", padx=5, pady=7
            )

            ttk.Entry(
                f,
                textvariable=self.ov[label],
                width=13
            ).grid(
                row=row, column=col+1,
                sticky="w"
            )

        self.olimit = tk.StringVar(value="10000")

        ttk.Label(
            f, text="Limite d'iterations:"
        ).grid(
            row=5, column=0,
            sticky="w", pady=7
        )

        ttk.Entry(
            f,
            textvariable=self.olimit,
            width=13
        ).grid(
            row=5, column=1,
            sticky="w"
        )

        ttk.Button(
            f,
            text="Calculer l'ordre de P",
            command=self.calc_order
        ).grid(
            row=6, column=0,
            columnspan=2, sticky="w", pady=10
        )

        self.oout = tk.Text(
            f,
            height=15,
            wrap="word",
            font=("Consolas", 10)
        )

        self.oout.grid(
            row=7, column=0,
            columnspan=4, sticky="nsew"
        )

        ttk.Label(
            f,
            text="Exemple : p=11, a=1, b=6, P=(2,7)"
        ).grid(
            row=8, column=0,
            columnspan=4, sticky="w", pady=8
        )

        f.columnconfigure(1, weight=1)
        f.columnconfigure(3, weight=1)
        f.rowconfigure(7, weight=1)


    def get_order_params(self):

        p = int(self.ov["p"].get())
        a = int(self.ov["a"].get())
        b = int(self.ov["b"].get())

        a, b = validate_curve(p, a, b)

        P = (
            int(self.ov["x de P"].get()) % p,
            int(self.ov["y de P"].get()) % p
        )

        if not on_curve(P, a, b, p):
            raise ValueError(
                f"P = {P} n'appartient pas a la courbe."
            )

        return p, a, b, P


    def calc_order(self):

        try:

            p, a, b, P = self.get_order_params()

            limit = int(self.olimit.get())

            if limit < 1:
                raise ValueError(
                    "La limite doit etre positive."
                )

            order, lines = point_order(P, a, p, limit)

            self.oout.delete("1.0", "end")
            self.oout.insert("end", "\n".join(lines))

        except Exception as ex:
            messagebox.showerror("Erreur ECC", str(ex))


    # ========================================================
    # OPTION 4 : OPERATIONS ECC
    # ========================================================

    def build_ecc(self, f):

        ttk.Label(
            f,
            text="Operations sur les courbes elliptiques",
            font=("Segoe UI", 13, "bold")
        ).grid(
            row=0, column=0,
            columnspan=4, sticky="w", pady=8
        )

        ttk.Label(
            f,
            text="Courbe : y² = x³ + ax + b (mod p)"
        ).grid(
            row=1, column=0,
            columnspan=4, sticky="w", pady=5
        )

        self.ev = {}

        fields = [
            ("p", "11"),
            ("a", "1"),
            ("b", "6"),
            ("x de P", "2"),
            ("y de P", "7"),
            ("x de Q", "5"),
            ("y de Q", "2"),
            ("Multiplicateur k", "40")
        ]

        for i, (label, value) in enumerate(fields):

            row = 2 + i // 2
            col = (i % 2) * 2

            self.ev[label] = tk.StringVar(value=value)

            ttk.Label(
                f, text=label + ":"
            ).grid(
                row=row, column=col,
                sticky="w", padx=5, pady=6
            )

            ttk.Entry(
                f,
                textvariable=self.ev[label],
                width=13
            ).grid(
                row=row, column=col+1,
                sticky="w"
            )

        operations = [
            "Addition P + Q",
            "Doublement 2P",
            "Multiplication kP (Double and Add)"
        ]

        self.eop = tk.StringVar(
            value=operations[2]
        )

        ttk.Label(
            f, text="Operation:"
        ).grid(
            row=6, column=0,
            sticky="w", pady=7
        )

        ttk.Combobox(
            f,
            textvariable=self.eop,
            values=operations,
            state="readonly",
            width=35
        ).grid(
            row=6, column=1,
            columnspan=3, sticky="w"
        )

        ttk.Button(
            f,
            text="Calculer",
            command=self.calc_ecc
        ).grid(
            row=7, column=0,
            columnspan=2, sticky="w", pady=10
        )

        self.eout = tk.Text(
            f,
            height=17,
            wrap="word",
            font=("Consolas", 10)
        )

        self.eout.grid(
            row=8, column=0,
            columnspan=4, sticky="nsew"
        )

        ttk.Label(
            f,
            text="Exemples : 2P, 4P, 12P, 40P, 100P..."
        ).grid(
            row=9, column=0,
            columnspan=4, sticky="w", pady=8
        )

        f.columnconfigure(1, weight=1)
        f.columnconfigure(3, weight=1)
        f.rowconfigure(8, weight=1)


    def calc_ecc(self):

        try:

            p = int(self.ev["p"].get())
            a = int(self.ev["a"].get())
            b = int(self.ev["b"].get())

            a, b = validate_curve(p, a, b)

            P = (
                int(self.ev["x de P"].get()) % p,
                int(self.ev["y de P"].get()) % p
            )

            Q = (
                int(self.ev["x de Q"].get()) % p,
                int(self.ev["y de Q"].get()) % p
            )

            if not on_curve(P, a, b, p):
                raise ValueError(
                    f"P = {P} n'appartient pas a la courbe."
                )

            if not on_curve(Q, a, b, p):
                raise ValueError(
                    f"Q = {Q} n'appartient pas a la courbe."
                )

            op = self.eop.get()

            if op == "Addition P + Q":

                result = add(P, Q, a, p)

                lines = [
                    "========== ADDITION DE POINTS ==========",
                    "",
                    f"P = {point_name(P)}",
                    f"Q = {point_name(Q)}",
                    "",
                    f"P + Q = {point_name(result)}"
                ]

            elif op == "Doublement 2P":

                result = add(P, P, a, p)

                lines = [
                    "========== DOUBLEMENT ==========",
                    "",
                    f"P = {point_name(P)}",
                    "",
                    "2P = P + P",
                    "",
                    f"2P = {point_name(result)}"
                ]

            else:

                k = int(self.ev["Multiplicateur k"].get())

                if abs(k) > 1000000:
                    raise ValueError(
                        "Pour cette application pedagogique, "
                        "limite k a 1 000 000."
                    )

                result, lines = scalar_mult(k, P, a, p)

            self.eout.delete("1.0", "end")
            self.eout.insert("end", "\n".join(lines))

        except Exception as ex:
            messagebox.showerror("Erreur ECC", str(ex))


# ============================================================
# 4. LANCEMENT DE L'APPLICATION
# ============================================================

if __name__ == "__main__":

    root = tk.Tk()

    app = App(root)

    root.mainloop()
