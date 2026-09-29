import re, shutil, datetime, sys

ARQ = "frontend/src/app/dashboard/agendamento/page.tsx"
src = open(ARQ, encoding="utf-8").read()

# Backup
bak = f"{ARQ}.bak-{datetime.datetime.now():%Y%m%d-%H%M%S}"
shutil.copy(ARQ, bak)
print(f"[OK] Backup criado: {bak}")

# Idempotencia
if "modalCalendario" in src:
    print("[AVISO] Patch ja aplicado. Nada a fazer.")
    sys.exit(0)

# 1) ESTADOS - inserir apos a linha do editItem
alvo_estado = "  const [editItem, setEditItem] = useState<Agendamento | null>(null);"
if alvo_estado not in src:
    print("[ERRO] Nao achei a linha do editItem. Abortando."); sys.exit(1)
estados = alvo_estado + "\n" + \
    "  const [modalCalendario, setModalCalendario] = useState(false);\n" + \
    "  const [modalCargaDiaria, setModalCargaDiaria] = useState(false);\n" + \
    "  const [diaSelecionado, setDiaSelecionado] = useState<string>('2026-09-24');"
src = src.replace(alvo_estado, estados, 1)
print("[OK] Estados adicionados.")

# 2) onClick no botao Calendario
btn_cal = '<button className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-xl text-xs font-bold transition flex items-center gap-2">'
btn_cal_novo = '<button onClick={() => setModalCalendario(true)} className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-xl text-xs font-bold transition flex items-center gap-2 cursor-pointer">'
if btn_cal not in src:
    print("[ERRO] Nao achei o botao Calendario. Abortando."); sys.exit(1)
src = src.replace(btn_cal, btn_cal_novo, 1)
print("[OK] onClick Calendario adicionado.")

# 3) onClick no botao Carga Diaria
btn_carga = '<button className="px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white rounded-xl text-xs font-bold transition flex items-center gap-2">'
btn_carga_novo = '<button onClick={() => setModalCargaDiaria(true)} className="px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white rounded-xl text-xs font-bold transition flex items-center gap-2 cursor-pointer">'
if btn_carga not in src:
    print("[ERRO] Nao achei o botao Carga Diaria. Abortando."); sys.exit(1)
src = src.replace(btn_carga, btn_carga_novo, 1)
print("[OK] onClick Carga Diaria adicionado.")

# 4) MODAIS - inserir antes do ultimo </div> que fecha o return
modais = r'''
      {modalCalendario && (
        <div className="fixed inset-0 bg-black/70 backdrop-blur-sm z-50 flex items-center justify-center p-4" onClick={() => setModalCalendario(false)}>
          <div className="bg-slate-900 border border-slate-700 rounded-2xl w-full max-w-4xl max-h-[85vh] overflow-y-auto p-6" onClick={(e) => e.stopPropagation()}>
            <div className="flex items-center justify-between mb-4">
              <div>
                <h2 className="text-xl font-black text-white">Calendario Mensal da Clinica</h2>
                <p className="text-xs text-slate-400 mt-1">Setembro / 2026 - dias com agendamentos destacados.</p>
              </div>
              <button onClick={() => setModalCalendario(false)} className="text-slate-400 hover:text-white cursor-pointer"><X className="w-5 h-5" /></button>
            </div>
            <div className="grid grid-cols-7 gap-2 mb-2 text-center text-[10px] font-black text-slate-500 uppercase">
              {['Dom','Seg','Ter','Qua','Qui','Sex','Sab'].map((d) => (<div key={d}>{d}</div>))}
            </div>
            <div className="grid grid-cols-7 gap-2">
              {Array.from({ length: 2 }).map((_, i) => (<div key={`v-${i}`} />))}
              {Array.from({ length: 30 }).map((_, i) => {
                const dia = i + 1;
                const dataStr = `2026-09-${String(dia).padStart(2, '0')}`;
                const doDia = agendamentos.filter((a) => a.dataHora.startsWith(dataStr));
                const temAgenda = doDia.length > 0;
                return (
                  <button key={dia} type="button" onClick={() => { setDiaSelecionado(dataStr); setModalCalendario(false); setModalCargaDiaria(true); }} className={`aspect-square rounded-xl border text-sm flex flex-col items-center justify-center transition cursor-pointer ${temAgenda ? 'bg-blue-600/20 border-blue-500/50 text-white hover:bg-blue-600/40' : 'bg-slate-800/50 border-slate-700 text-slate-400 hover:bg-slate-800'}`}>
                    <span className="font-bold">{dia}</span>
                    {temAgenda && (<span className="text-[9px] mt-0.5 text-blue-300 font-black">{doDia.length} ag.</span>)}
                  </button>
                );
              })}
            </div>
            <div className="mt-4 flex items-center gap-4 text-[10px] text-slate-400">
              <span className="flex items-center gap-1"><span className="w-3 h-3 rounded bg-blue-600/40 border border-blue-500/50 inline-block" /> Com agendamentos</span>
              <span className="flex items-center gap-1"><span className="w-3 h-3 rounded bg-slate-800 border border-slate-700 inline-block" /> Livre</span>
            </div>
          </div>
        </div>
      )}

      {modalCargaDiaria && (
        <div className="fixed inset-0 bg-black/70 backdrop-blur-sm z-50 flex items-center justify-center p-4" onClick={() => setModalCargaDiaria(false)}>
          <div className="bg-slate-900 border border-slate-700 rounded-2xl w-full max-w-3xl max-h-[85vh] overflow-y-auto p-6" onClick={(e) => e.stopPropagation()}>
            <div className="flex items-center justify-between mb-4">
              <div>
                <h2 className="text-xl font-black text-white">Carga Diaria &amp; Lista de Pacientes</h2>
                <p className="text-xs text-slate-400 mt-1">Data: {diaSelecionado} - maximo de 3 atendimentos simultaneos nos 3 consultorios.</p>
              </div>
              <button onClick={() => setModalCargaDiaria(false)} className="text-slate-400 hover:text-white cursor-pointer"><X className="w-5 h-5" /></button>
            </div>
            <input type="date" value={diaSelecionado} onChange={(e) => setDiaSelecionado(e.target.value)} className="mb-4 px-4 py-2 bg-slate-800 border border-slate-700 rounded-xl text-slate-200 text-sm" />
            {(() => {
              const doDia = agendamentos.filter((a) => a.dataHora.startsWith(diaSelecionado));
              if (doDia.length === 0) {
                return (<div className="text-center py-10 text-slate-500 text-sm">Nenhum paciente agendado para esta data.</div>);
              }
              return (
                <div className="space-y-2">
                  <div className="flex items-center justify-between px-2 mb-2">
                    <span className="text-xs font-black text-slate-400 uppercase">{doDia.length} paciente(s) no dia</span>
                    {doDia.length > 3 && (<span className="text-[10px] font-black text-amber-400">Acima do limite de 3 simultaneos - verificar horarios</span>)}
                  </div>
                  {doDia.map((item) => (
                    <div key={item.id} className="flex items-center justify-between bg-slate-800/60 border border-slate-700 rounded-xl px-4 py-3">
                      <div className="flex flex-col">
                        <span className="text-sm font-bold text-white">{item.dataHora.split('T')[1]} - {item.pacienteNome}</span>
                        <span className="text-[11px] text-slate-400">CPF {item.cpf} - {item.medico} - {item.sala}</span>
                        <span className="text-[10px] text-blue-300 mt-0.5">{item.tuss}</span>
                      </div>
                      <span className="text-[10px] font-black px-2 py-1 rounded-lg bg-emerald-500/20 text-emerald-400 border border-emerald-500/30">{item.status}</span>
                    </div>
                  ))}
                </div>
              );
            })()}
          </div>
        </div>
      )}
'''

# Inserir os modais antes do fechamento final do componente.
# Estrategia: localizar a ultima ocorrencia de "    </div>\n  );\n}" ou variacoes.
padrao = re.compile(r"(\n\s*</div>\s*\n\s*\);\s*\n\s*}\s*)$")
m = padrao.search(src.rstrip() + "\n")
if not m:
    print("[ERRO] Nao encontrei o fechamento do return/componente. Nada foi salvo alem do backup.")
    sys.exit(1)

pos = m.start()
src = src[:pos] + "\n" + modais + src[pos:]
print("[OK] Modais inseridos antes do fechamento do componente.")

open(ARQ, "w", encoding="utf-8").write(src)
print("[OK] Arquivo salvo com sucesso.")
print("\nProximo passo: docker compose build frontend && docker compose up -d frontend")
