import tkinter as tk
from tkinter import ttk, messagebox
from math import gcd

def inv(a, n):
    if gcd(a, n) != 1:
        raise ValueError(f"Pas d'inverse : PGCD({a}, {n}) != 1")
    return pow(a, -1, n)

def add(P, Q, a, p):
    if P is None: return Q
    if Q is None: return P
    x1,y1=P; x2,y2=Q
    if x1 == x2 and (y1+y2) % p == 0: return None
    if P == Q:
        if (2*y1) % p == 0: return None
        lam = ((3*x1*x1+a) * inv((2*y1) % p, p)) % p
    else:
        lam = ((y2-y1) * inv((x2-x1) % p, p)) % p
    x3 = (lam*lam-x1-x2) % p
    y3 = (lam*(x1-x3)-y1) % p
    return x3,y3

def on_curve(P,a,b,p):
    x,y=P
    return (y*y - (x*x*x+a*x+b)) % p == 0

class App:
    def __init__(self, root):
        self.root=root
        root.title("Calculatrice modulaire & ECC")
        root.geometry("760x640")
        root.minsize(650,550)
        ttk.Label(root,text="Calculatrice de cryptographie",font=("Segoe UI",17,"bold")).pack(pady=12)
        nb=ttk.Notebook(root); nb.pack(fill="both",expand=True,padx=12,pady=8)
        m=ttk.Frame(nb,padding=14); e=ttk.Frame(nb,padding=14)
        nb.add(m,text="Calcul modulo n"); nb.add(e,text="Ordre du point P")
        self.build_mod(m); self.build_ecc(e)

    def build_mod(self,f):
        ttk.Label(f,text="Calculatrice modulaire",font=("Segoe UI",13,"bold")).grid(row=0,column=0,columnspan=2,sticky="w",pady=8)
        self.av=tk.StringVar(value="3"); self.bv=tk.StringVar(value="4"); self.nv=tk.StringVar(value="11")
        self.op=tk.StringVar(value="Inverse de a")
        for i,(lab,var) in enumerate([("Valeur a",self.av),("Valeur b",self.bv),("Modulo n",self.nv)],1):
            ttk.Label(f,text=lab+":").grid(row=i,column=0,sticky="w",pady=6)
            ttk.Entry(f,textvariable=var,width=22).grid(row=i,column=1,sticky="w")
        ops=["a mod n","-a mod n","Inverse de a","(a+b) mod n","(a-b) mod n","(a*b) mod n","a / b mod n","a puissance b mod n","PGCD(a,n)"]
        ttk.Label(f,text="Opération:").grid(row=4,column=0,sticky="w",pady=6)
        ttk.Combobox(f,textvariable=self.op,values=ops,state="readonly",width=22).grid(row=4,column=1,sticky="w")
        ttk.Button(f,text="Calculer",command=self.calc_mod).grid(row=5,column=0,columnspan=2,sticky="w",pady=12)
        self.mout=tk.Text(f,height=12,wrap="word",font=("Consolas",10)); self.mout.grid(row=6,column=0,columnspan=2,sticky="nsew")
        f.columnconfigure(1,weight=1); f.rowconfigure(6,weight=1)

    def calc_mod(self):
        try:
            a=int(self.av.get()); b=int(self.bv.get()); n=int(self.nv.get())
            if n<=0: raise ValueError("n doit être strictement positif.")
            op=self.op.get()
            if op=="a mod n": s=f"{a} mod {n} = {a%n}"
            elif op=="-a mod n": s=f"-{a} mod {n} = {(-a)%n}"
            elif op=="Inverse de a":
                r=inv(a%n,n); s=f"{a}^(-1) mod {n} = {r}\nVérification : {a} × {r} mod {n} = {(a*r)%n}"
            elif op=="(a+b) mod n": s=f"({a}+{b}) mod {n} = {(a+b)%n}"
            elif op=="(a-b) mod n": s=f"({a}-{b}) mod {n} = {(a-b)%n}"
            elif op=="(a*b) mod n": s=f"({a}×{b}) mod {n} = {(a*b)%n}"
            elif op=="a / b mod n":
                r=inv(b%n,n); s=f"{a}/{b} mod {n} = {a} × {r} mod {n} = {(a*r)%n}"
            elif op=="a puissance b mod n":
                if b<0: raise ValueError("b doit être positif ou nul.")
                s=f"{a}^{b} mod {n} = {pow(a,b,n)}"
            else: s=f"PGCD({a},{n}) = {gcd(a,n)}"
            self.mout.delete("1.0","end"); self.mout.insert("end",s)
        except Exception as ex: messagebox.showerror("Erreur",str(ex))

    def build_ecc(self,f):
        ttk.Label(f,text="Courbe : y² = x³ + a·x + b (mod p)",font=("Segoe UI",13,"bold")).grid(row=0,column=0,columnspan=4,sticky="w",pady=8)
        defaults=[("p (modulo)", "11"),("a", "1"),("b", "6"),("x de P", "2"),("y de P", "7")]
        self.ev={}
        for i,(lab,val) in enumerate(defaults):
            row=1+i//2; col=(i%2)*2
            self.ev[lab]=tk.StringVar(value=val)
            ttk.Label(f,text=lab+":").grid(row=row,column=col,sticky="w",padx=(0,5),pady=7)
            ttk.Entry(f,textvariable=self.ev[lab],width=12).grid(row=row,column=col+1,sticky="w")
        ttk.Label(f,text="Limite d'itérations:").grid(row=4,column=0,sticky="w",pady=7)
        self.limit=tk.StringVar(value="10000")
        ttk.Entry(f,textvariable=self.limit,width=12).grid(row=4,column=1,sticky="w")
        ttk.Button(f,text="Calculer l'ordre n",command=self.calc_order).grid(row=5,column=0,columnspan=2,sticky="w",pady=10)
        self.eout=tk.Text(f,height=15,wrap="word",font=("Consolas",10)); self.eout.grid(row=6,column=0,columnspan=4,sticky="nsew")
        ttk.Label(f,text="Exemple prérempli : p=11, a=1, b=6, P=(2,7) → ordre n=13").grid(row=7,column=0,columnspan=4,sticky="w",pady=8)
        f.columnconfigure(1,weight=1); f.columnconfigure(3,weight=1); f.rowconfigure(6,weight=1)

    def calc_order(self):
        try:
            p=int(self.ev["p (modulo)"].get()); a=int(self.ev["a"].get())%p
            b=int(self.ev["b"].get())%p; P=(int(self.ev["x de P"].get())%p,int(self.ev["y de P"].get())%p)
            limit=int(self.limit.get())
            if p<2 or limit<1: raise ValueError("p doit être >=2 et la limite >0.")
            if (4*pow(a,3,p)+27*pow(b,2,p))%p==0: raise ValueError("Courbe singulière : choisir une courbe non singulière.")
            if not on_curve(P,a,b,p): raise ValueError(f"P={P} n'appartient pas à cette courbe.")
            lines=[f"Courbe : y² = x³ + {a}x + {b} (mod {p})",f"P = {P}","","Calcul successif :"]
            current=None; order=None
            for k in range(1,limit+1):
                current=add(current,P,a,p)
                lines.append(f"{k}P = {'O (point à l’infini)' if current is None else current}")
                if current is None:
                    order=k; break
            if order is None: lines.append(f"\nOrdre non trouvé dans la limite {limit}. Augmente la limite.")
            else: lines.append(f"\nORDRE DU POINT : n = {order}")
            self.eout.delete("1.0","end"); self.eout.insert("end","\n".join(lines))
        except Exception as ex: messagebox.showerror("Erreur ECC",str(ex))

if __name__=="__main__":
    root=tk.Tk(); App(root); root.mainloop()
