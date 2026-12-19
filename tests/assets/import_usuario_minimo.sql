-- Banco mínimo aceito pelo ImportFromDB (HMI_Events.py).
-- O teste monta o .db temporário a partir deste script: um .db
-- commitado cairia no "*.db" do .gitignore e seria binário opaco.
-- Tabelas exigidas na validação: TiposDeAtivo, SubtiposDeAtivo,
-- Setores, Bolsa, Cotações, MoedasFiat, TributaçãoDTBolsa,
-- TributaçãoSTBolsa, TributaçãoDTCripto e TributaçãoSTCripto.
-- Corretoras é lida antes da validação e Perfil fornece
-- usuário (coluna 0) e email (coluna 2) do usuário importado.
CREATE TABLE Perfil (Usuário TEXT, Senha TEXT, Email TEXT,
                     TaxaB3Per REAL, MoedaCorrente TEXT,
                     GastoMensal REAL, MesesDeReserva REAL,
                     Aplicar REAL, MontanteAplicado REAL,
                     MontanteEmAplicacao REAL, Rendimento REAL);
INSERT INTO Perfil VALUES ('importado_db_teste', 'senha1',
                           'importado_db_teste@example.com',
                           0.03, 'BRL', 0, 0, 0, 0, 0, 0);
CREATE TABLE Corretoras (Corretora TEXT, MoedaCorrente TEXT,
                         ContaCorrente REAL);
CREATE TABLE TiposDeAtivo (TipoDeAtivo TEXT);
CREATE TABLE SubtiposDeAtivo (TipoDeAtivo TEXT, SubtipoDeAtivo TEXT);
CREATE TABLE Setores (Setor TEXT);
CREATE TABLE Bolsa (Ativo TEXT, TipoDeAtivo TEXT,
                    SubtipoDeAtivo TEXT, Setor TEXT);
CREATE TABLE Cotações (Modo TEXT, DataDeAtualização DATETIME,
                       Ativo TEXT, Cotação REAL);
CREATE TABLE MoedasFiat (MoedaFiat TEXT);
CREATE TABLE TributaçãoDTBolsa (MesAno DATETIME, Resultado REAL);
CREATE TABLE TributaçãoSTBolsa (MesAno DATETIME, Resultado REAL);
CREATE TABLE TributaçãoDTCripto (MesAno DATETIME, Resultado REAL);
CREATE TABLE TributaçãoSTCripto (MesAno DATETIME, Resultado REAL);
