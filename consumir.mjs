// Consumo local de um commit de jcem-pro/marcas, sem credenciais em produção.
import { execFileSync } from 'node:child_process';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { realpathSync, lstatSync, readFileSync, writeFileSync, mkdirSync } from 'node:fs';

const origem = 'https://github.com/jcem-pro/marcas';
const fonte = realpathSync(dirname(fileURLToPath(import.meta.url)));
const destino = realpathSync('.');
const git = (cwd, ...args) => execFileSync('git', args, { cwd });
const texto = (cwd, ...args) => git(cwd, ...args).toString().trim();
for (const cwd of [fonte, destino]) {
  if (realpathSync(texto(cwd, 'rev-parse', '--show-toplevel')) !== cwd)
    throw Error('Use a raiz Git do consumidor');
}
if (!/^(https:\/\/github\.com\/|git@github\.com:)jcem-pro\/marcas(?:\.git)?$/i.test(texto(fonte,'remote','get-url','origin')) || destino === fonte)
  throw Error('Confira os projetos de origem e destino');
const [acao, marca] = process.argv.slice(2);
const adotar = acao === '--adotar';
if (process.argv.length !== (adotar ? (marca ? 4 : 3) : 2))
  throw Error('Use --adotar [marca] ou nenhum argumento');

function local(rel) {
  let path = destino;
  for (const parte of rel.split('/')) {
    if (!/^[a-zA-Z0-9][a-zA-Z0-9._-]*$/.test(parte)) throw Error('Caminho inválido');
    path = join(path,parte);
    const st = lstatSync(path,{throwIfNoEntry:false});
    if (st && (st.isSymbolicLink() || (st.isFile() && st.nlink>1) || realpathSync(path)!==path))
      throw Error('Caminho indireto em '+rel);
  }
  return path;
}
const lock = local('marca.json');
const atual = lstatSync(lock,{throwIfNoEntry:false}) && JSON.parse(readFileSync(lock,'utf8'));
if (atual && atual.origem !== origem) throw Error('O manifesto existente tem outra origem');
if (!adotar && !atual) throw Error('Use --adotar para criar o manifesto');
const commit = adotar ? texto(fonte,'rev-parse','HEAD') : atual.commit;
const slug = marca || atual?.marca || 'jeancarloem';
if (!/^[0-9a-f]{40}$/.test(commit) || !/^[a-z0-9-]+(?:\.[a-z0-9-]+)*$/.test(slug)) throw Error('Referência inválida');
// A revisão Git fixa a lista de versões. latest nunca é uma segunda fonte.
const catalogo = JSON.parse(git(fonte,'show',commit+':site/catalogo.json'));
const dados = catalogo.marcas[slug];
if (!dados) throw Error('Marca ausente no catálogo');
const versao = dados.versoes && Object.keys(dados.versoes)
  .filter(v => /^v[1-9][0-9]*$/.test(v))
  .sort((a,b) => Number(b.slice(1))-Number(a.slice(1)))[0];
if (dados.versoes && !versao) throw Error('Versão inválida');
const base = 'oficial/'+slug+'/'+(versao ? versao+'/' : '');
const arquivos = new Map();
for (const nome of ['simbolo-cor','simbolo-inversa','horizontal-cor','horizontal-inversa']) {
  for (const ext of ['svg','png','webp']) {
    const rel = ext+'/'+nome+'.'+ext;
    arquivos.set('marcas/'+slug+'/'+rel,git(fonte,'show',commit+':'+base+rel));
  }
}
const manifesto = {origem,commit,marca:slug,versao,arquivos:[...arquivos.keys()]};
arquivos.set('marca.json',Buffer.from(JSON.stringify(manifesto,null,2)+'\n'));
const pendentes=[];
for (const [rel,conteudo] of arquivos) {
  const path=local(rel);
  if (!lstatSync(path,{throwIfNoEntry:false}) || !readFileSync(path).equals(conteudo))
    pendentes.push({path,conteudo,rel});
}
if (!adotar && pendentes.length) throw Error('Divergência em '+pendentes.map(p=>p.rel).join(', '));
for (const {path,conteudo} of pendentes) {
  mkdirSync(dirname(path),{recursive:true});
  writeFileSync(path,conteudo);
}
console.log(slug,commit,pendentes.length,'atualizações');
