import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk

root=tk.Tk();root.title("Library");root.geometry("1100x650")
books=[];issued=[]

# ------------ BG IMAGE ------------
bg_raw=Image.open("bg1.jpg")
def upd(e):
    img=ImageTk.PhotoImage(bg_raw.resize((e.width,e.height)))
    bg_lbl.config(image=img);bg_lbl.image=img
bg_lbl=tk.Label(root);bg_lbl.place(relw=1,relh=1);root.bind("<Configure>",upd)

# ------------ CENTER + POPUP ------------
def center(w,W=530,H=450):
    w.update_idletasks()
    sw,sh=w.winfo_screenwidth(),w.winfo_screenheight()
    w.geometry(f"{W}x{H}+{sw//2-W//2}+{sh//2-H//2}")
def popup(t,W=530,H=450):
    w=tk.Toplevel(root);w.title(t);w.config(bg="white");center(w,W,H)
    tk.Label(w,text=t,font=("Arial",18,"bold"),bg="#333",fg="white").pack(fill="x")
    return w

# ------------ IMPROVED AUTOCOMPLETE ------------
class AutoComplete:
    def _init_(self,entry,win,data):
        self.e=entry;self.win=win;self.data=data;self.lb=None
        entry.bind("<KeyRelease>",self.show)
        entry.bind("<FocusOut>",lambda e:self.hide())
    def hide(self):
        if self.lb:self.lb.destroy();self.lb=None
    def show(self,e):
        t=self.e.get().lower().strip();self.hide()
        if not t:return
        matches=[v for v in self.data if t in v.lower()]
        if not matches:return
        self.lb=tk.Listbox(self.win,width=40,height=min(5,len(matches)))
        x=self.e.winfo_x();y=self.e.winfo_y()+self.e.winfo_height()
        self.lb.place(x=x,y=y)
        for m in matches:self.lb.insert(tk.END,m)
        self.lb.bind("<<ListboxSelect>>",self.pick)
    def pick(self,e):
        if not self.lb.curselection():return
        val=self.lb.get(self.lb.curselection()).split(" - ")[0]
        self.e.delete(0,tk.END);self.e.insert(0,val);self.hide()

# ------------ ADD BOOK ------------
def add_book():
    w=popup("Add Book")
    ids,title,auth,qty=[tk.Entry(w,font=12) for _ in range(4)]
    labs=["Book ID","Title","Author","Quantity"]
    for i,(l,e) in enumerate(zip(labs,[ids,title,auth,qty])):
        tk.Label(w,text=l,bg="white").place(x=60,y=90+50*i);e.place(x=200,y=90+50*i)
    def save():
        try:q=int(qty.get())
        except:return messagebox.showerror("Err","Invalid Quantity")
        books.append({"id":ids.get(),"title":title.get(),"author":auth.get(),"qty":q})
        messagebox.showinfo("OK","Book Added");w.destroy()
    tk.Button(w,text="Save",bg="#27ae60",fg="white",command=save).place(x=220,y=300)

# ------------ DELETE BOOK ------------
def del_book():
    w=popup("Delete Book")
    e=tk.Entry(w,font=12);tk.Label(w,text="Book ID or Title",bg="white").pack(pady=20);e.pack()
    def d():
        k=e.get().lower()
        for b in books:
            if b["id"].lower()==k or b["title"].lower()==k:
                books.remove(b);messagebox.showinfo("Done","Deleted");w.destroy();return
        messagebox.showerror("Err","Not found")
    tk.Button(w,text="Delete",bg="#c0392b",fg="white",command=d).pack(pady=20)

# ------------ ISSUE BOOK ------------
def issue_book():
    w=popup("Issue Book",550,520)
    sid,name,bk,qty=[tk.Entry(w,font=12) for _ in range(4)]
    labs=["Student ID","Student Name","Book ID/Title","Quantity"]
    for i,(l,e) in enumerate(zip(labs,[sid,name,bk,qty])):
        tk.Label(w,text=l,bg="white").place(x=40,y=90+60*i);e.place(x=220,y=90+60*i)

    AutoComplete(bk,w,[f"{b['id']} - {b['title']} (Qty:{b['qty']})" for b in books])

    def ok():
        try:q=int(qty.get())
        except:return messagebox.showerror("Err","Invalid qty")
        key=bk.get().lower()
        for b in books:
            if b["id"].lower()==key or b["title"].lower()==key:
                if b["qty"]<q:return messagebox.showerror("Err","Not enough stock")
                b["qty"]-=q
                issued.append({"sid":sid.get(),"name":name.get(),"book":b["title"],"qty":q})
                messagebox.showinfo("OK","Issued");w.destroy();return
        messagebox.showerror("Err","Book not found")

    tk.Button(w,text="Issue",bg="#3498db",fg="white",command=ok).place(x=220,y=350)

# ------------ RETURN BOOK ------------
def return_book():
    w=popup("Return Book",550,450)
    sid,bk,qty=[tk.Entry(w,font=12) for _ in range(3)]
    labs=["Student ID","Book ID/Title","Return Qty"]
    for i,(l,e) in enumerate(zip(labs,[sid,bk,qty])):
        tk.Label(w,text=l,bg="white").place(x=40,y=90+60*i);e.place(x=220,y=90+60*i)

    AutoComplete(bk,w,[f"{b['id']} - {b['title']} (Qty:{b['qty']})" for b in books])

    def ret():
        try:q=int(qty.get())
        except:return messagebox.showerror("Err","Invalid qty")
        key=bk.get().lower()
        for r in issued:
            if r["sid"]==sid.get() and (r["book"].lower()==key or r["book"].lower()==key):
                if q>r["qty"]:return messagebox.showerror("Err","Return exceeds issued")
                for b in books:
                    if b["id"].lower()==key or b["title"].lower()==key:b["qty"]+=q
                r["qty"]-=q
                if r["qty"]==0:issued.remove(r)
                messagebox.showinfo("OK","Returned");w.destroy();return
        messagebox.showerror("Err","Record not found")
    tk.Button(w,text="Return",bg="#2ecc71",fg="white",command=ret).place(x=220,y=300)

# ------------ VIEW BOOKS ------------
def view_books():
    w=popup("Book List",700,450)
    f=tk.Frame(w,bg="white");f.pack(fill="both",expand=1,padx=10,pady=10)
    cols=("ID","Title","Author","Qty")
    tv=ttk.Treeview(f,columns=cols,show="headings")
    for c in cols:tv.heading(c,text=c);tv.column(c,width=160)
    scr=ttk.Scrollbar(f,orient="vertical",command=tv.yview)
    tv.config(yscrollcommand=scr.set)
    tv.grid(row=0,column=0,sticky="nsew");scr.grid(row=0,column=1,sticky="ns")
    for b in books:tv.insert("",tk.END,values=(b["id"],b["title"],b["author"],b["qty"]))

# ------------ ISSUED DETAILS ------------
def issued_details():
    w=popup("Issued Books",650,450)
    f=tk.Frame(w,bg="white");f.pack(fill="both",expand=1,padx=10,pady=10)
    cols=("SID","Name","Book","Qty")
    tv=ttk.Treeview(f,columns=cols,show="headings")
    for c in cols:tv.heading(c,text=c);tv.column(c,width=150)
    scr=ttk.Scrollbar(f,orient="vertical",command=tv.yview)
    tv.config(yscrollcommand=scr.set)
    tv.grid(row=0,column=0,sticky="nsew");scr.grid(row=0,column=1,sticky="ns")
    for r in issued:tv.insert("",tk.END,values=(r["sid"],r["name"],r["book"],r["qty"]))

# ------------ BUTTONS ------------
def btn(t,cmd,col,r,c):
    b=tk.Button(root,text=t,bg=col,fg="white",font=("Arial",14,"bold"),width=15,height=2,command=cmd)
    b.place(relx=0.32+(c*0.25),rely=0.52+(r*0.16),anchor="center")
    b.bind("<Enter>",lambda e:b.config(bg="white",fg=col))
    b.bind("<Leave>",lambda e:b.config(bg=col,fg="white"))

tk.Label(root,text="📚 LIBRARY MANAGEMENT SYSTEM",font=("Arial",30,"bold"),bg="#000",fg="white").pack(fill="x")
tk.Label(root,text="Manage Books Easily",font=("Arial",14),bg="#222",fg="white").pack(fill="x")

btn("Add Book",add_book,"#1abc9c",0,0)
btn("Delete Book",del_book,"#e74c3c",0,1)
btn("Issue Book",issue_book,"#3498db",1,0)
btn("Return Book",return_book,"#2ecc71",1,1)
btn("Issued Details",issued_details,"#9b59b6",2,0)
btn("View Books",view_books,"#f39c12",2,1)

root.mainloop()
