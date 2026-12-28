from contextlib import closing
import json, sqlite3, os
from pathlib import Path
from datetime import datetime, timezone
from .motor import processar
from .arquivos import ler_entrada, exportar_resultado, ResultadoSessao
from .experiencia import rede_local, argumentos, comando_rede
from .cain_receiver import extend as cain_extend, feedback as cain_feedback
NAMESPACE="criador-marketing"
SERVICO="criar_variantes_textuais"
NOME="Criador de Conteúdo de Marketing"
ID="Marketron.criador-marketing"
COR="#C084FC"
EXEMPLO='{"produto":"Copo","fato":"Capacidade de 300 ml","cta":"Conheça o produto"}'

def processar_real(texto):
    return cain_extend(texto,processar,NAMESPACE)

def registrar(banco, entrada, resultado):
    banco=Path(banco)
    banco.parent.mkdir(parents=True,exist_ok=True)
    with closing(sqlite3.connect(banco)) as con, con:
        con.execute("CREATE TABLE IF NOT EXISTS execucoes(id INTEGER PRIMARY KEY, criado_em TEXT, entrada TEXT, resultado TEXT)")
        con.execute("INSERT INTO execucoes(criado_em,entrada,resultado) VALUES (?,?,?)",(datetime.now(timezone.utc).isoformat(),entrada,json.dumps(resultado,ensure_ascii=False)))

def main():
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("--autoteste",action="store_true")
    p.add_argument("--entrada",type=Path)
    argumentos(p)
    p.add_argument("--cain-feedback",nargs=2,metavar=("RECIBO","NOTA"))
    a=p.parse_args()
    if a.autoteste:
        print(json.dumps(processar(EXEMPLO),ensure_ascii=False));return
    if a.cain_feedback:
        recibo,nota=a.cain_feedback
        if nota not in ("1","-1"):raise ValueError("Nota CAIN: 1 ou -1")
        print(json.dumps(cain_feedback(NAMESPACE,recibo,nota=="1")));return
    if comando_rede(a,NAMESPACE):return
    if a.entrada:
        r,eid=rede_local(NAMESPACE).executar(SERVICO,processar_real,ler_entrada(a.entrada),"externa",a.chamada_id)
        print(json.dumps({**r,"experiencia_id":eid},ensure_ascii=False));return
    import tkinter as tk
    from tkinter import ttk,messagebox,filedialog
    if os.name=="nt":
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(ID)
    root=tk.Tk();root.title(NOME+" — 0.4.0");root.geometry("950x730");root.minsize(680,600);root.configure(bg="#0A1428")
    from .tema import instalar
    instalar(root,COR)
    base=Path(__file__).resolve().parent.parent/"identidade_visual"
    logo=tk.PhotoImage(file=str(base/"logo.png"));root.iconphoto(True,logo)
    if os.name=="nt":root.iconbitmap(str(base/"app.ico"))
    tk.Label(root,text=NOME,font=("Segoe UI",22,"bold"),bg="#0A1428",fg=COR).pack(pady=18)
    tk.Label(root,text="JSON: produto, fato confirmado e chamada (cta).",bg="#0A1428",fg="white").pack()
    ttk.Label(root,text="01  ·  Dados de entrada",style="Section.TLabel").pack(anchor="w",padx=22,pady=(8,0))
    entrada=tk.Text(root,height=7,bg="#162740",fg="white",insertbackground="white",wrap="word");entrada.pack(fill="x",padx=22,pady=10)
    barra=ttk.Frame(root);barra.pack(fill="x",padx=22)
    modo=tk.BooleanVar(value=True)
    saida=tk.Text(root,bg="#162740",fg="white",state="disabled",wrap="word")
    sessao=ResultadoSessao()
    def limpar_saida():
        sessao.limpar()
        saida.configure(state="normal");saida.delete("1.0","end");saida.configure(state="disabled")
    def importar():
        path=filedialog.askopenfilename(title="Importar entrada",filetypes=[("JSON ou texto","*.json *.txt"),("Todos","*.*")])
        if not path:return
        try:
            raw=ler_entrada(path);limpar_saida()
            entrada.delete("1.0","end");entrada.insert("1.0",raw)
            messagebox.showinfo("Importado","Confira a entrada e desmarque Modo Aula para registrar e exportar o resultado real.")
        except Exception as exc:messagebox.showerror("Importação",str(exc))
    def exportar():
        try:
            r=sessao.obter(entrada.get("1.0","end-1c"),modo.get())
            if r.get("tipo")!="CreativePack":raise ValueError("Use a entrada estruturada que produz CreativePack.")
            path=filedialog.asksaveasfilename(initialfile="creative.json",defaultextension=".json",filetypes=[("JSON","*.json")])
            if path:
                exportar_resultado(path,r);messagebox.showinfo("Exportação","Pacote salvo. Importe no Marketron.")
        except Exception as exc:messagebox.showerror("Exportação",str(exc))

    def exemplo():
        modo.set(True);limpar_saida();entrada.delete("1.0","end");entrada.insert("1.0",EXEMPLO)
    def executar():
        limpar_saida()
        try:
            e=entrada.get("1.0","end-1c")
            if modo.get():r=processar(e)
            else:
                r,eid=rede_local(NAMESPACE).executar(SERVICO,processar_real,e)
                r={**r,"experiencia_id":eid}
                registrar(Path(os.environ.get("LOCALAPPDATA",str(Path.home()/".local/share")))/ID/"dados.sqlite",e,r)
            sessao.guardar(e,r,modo.get())
            saida.configure(state="normal");saida.delete("1.0","end");saida.insert("1.0",json.dumps(r,ensure_ascii=False,indent=2));saida.configure(state="disabled")
        except Exception as e:messagebox.showerror("Entrada inválida",str(e))
    ttk.Button(barra,text="Exemplo — Modo Aula",command=exemplo).grid(row=0,column=0,sticky="w")
    ttk.Button(barra,text="Criar propostas textuais",command=executar,style="Accent.TButton").grid(row=0,column=1,sticky="w",padx=8)
    def avaliar_cain():
        if modo.get():return
        from tkinter import simpledialog
        receipt=simpledialog.askstring("CAIN - feedback","Recibo CAIN mostrado na proposta (copie o campo receipt):",parent=root)
        if not receipt:return
        try:
            nota=messagebox.askyesnocancel("CAIN - feedback","A proposta foi util? Sim = util; nao = rejeitada; cancelar = sem registro.",parent=root)
            if nota is not None:
                cain_feedback(NAMESPACE,receipt,nota)
                messagebox.showinfo("CAIN","Feedback registrado no grafo separado.")
        except Exception as exc:messagebox.showerror("CAIN",str(exc))
    ttk.Button(barra,text="Avaliar proposta CAIN",command=avaliar_cain).grid(row=0,column=2,sticky="w",padx=4)
    ttk.Checkbutton(barra,text="Modo Aula — sem gravação de experiência",variable=modo).grid(row=1,column=0,columnspan=2,sticky="w",pady=(4,0))
    arquivos=ttk.Frame(root);arquivos.pack(fill="x",padx=22,pady=(0,8))
    ttk.Button(arquivos,text="Importar arquivo",command=importar).pack(side="left")
    ttk.Button(arquivos,text="Exportar CreativePack",command=exportar).pack(side="left",padx=8)
    ttk.Label(root,text="02  ·  Resultado da operação",style="Section.TLabel").pack(anchor="w",padx=22,pady=(4,0))
    saida.pack(fill="both",expand=True,padx=22,pady=14);exemplo();root.mainloop()
if __name__=="__main__":main()
