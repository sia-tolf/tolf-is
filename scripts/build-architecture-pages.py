#!/usr/bin/env python3
"""Build the public technical architecture documentation in EN, RU and LV."""
from pathlib import Path
from html import escape
import json
import xml.etree.ElementTree as ET
from public_page_shell import document

ROOT = Path(__file__).resolve().parents[1]
LANGS = ('en', 'ru', 'lv')
COPY = {
'ru': {
 'title': 'Архитектура TOLF',
 'description': 'Техническая документация TOLF: управляющий и транспортный контуры, профили подключения, маршрутизация, DNS и наблюдение за сеансами.',
 'lead': 'TOLF Network Suite построен как распределённая сетевая система. Способ подключения, точка входа, направление выхода, обработка DNS и управление доступом рассматриваются как независимые задачи. Ниже описаны реализованные принципы и границы их применения.',
 'updated': 'Актуальность описания: декабрь 2026 года.',
 'control': 'Управляющий контур · Лондон', 'control_detail': 'API, профили, политики, учёт',
 'control_link': 'Доставка настроек и статистики',
 'nodes': 'Транспортный контур', 'nodes_detail': 'Рига · Москва · Санкт-Петербург · Нью-Йорк',
 'device': 'Устройство', 'internet': 'Интернет',
 'diagram_caption': 'Лондон управляет конфигурацией и получает статистику. Пользовательский VPN-трафик обслуживается VPN-узлами, а не обязательно проходит через управляющий сервер. Схема отражает логические роли, а не физическую топологию всех каналов.',
 'toc': 'Содержание',
 'sections': [
 ('control-plane', 'Управление и передача данных', [
 'Управляющий API хранит сведения об аккаунтах, устройствах и желаемой сетевой политике, формирует профили и собирает статистику. VPN-узлы устанавливают туннели, аутентифицируют подключения в соответствии с их протоколом и применяют маршрутизацию.',
 'Для управляемых профилей IKEv2 используется версионирование настроек и подтверждение их применения. Изменение в кабинете и фактически действующие сетевые правила не считаются одним и тем же состоянием. Доступность API также не является доказательством работоспособности всех VPN-узлов.']),
 ('clients', 'Подключение и жизненный цикл профиля', [
 'Используются системные VPN-клиенты и существующие приложения. IKEv2/IPsec обслуживается strongSwan, AnyConnect/OpenConnect использует ocserv; поддерживаются решения семейства WireGuard, включая AmneziaWG. Shadowrocket и Clash предоставляют среду для клиентской маршрутизации поверх поддерживаемых ими протоколов.',
 'Форматы установки зависят от платформы: Apple .mobileconfig, Android strongSwan .sswan, пакеты и скрипты настройки Windows, конфигурации и подписки для клиентов с правилами. В поддерживаемых сценариях один комплект содержит подключения к нескольким узлам. AnyConnect может использовать клиентский сертификат. У профилей предусмотрены операции выдачи и отзыва; возможности различаются по типу клиента.']),
 ('routing', 'Раздельный вход и выход', [
 'VPN-туннель заканчивается на точке входа. На этом узле политика маршрутизации определяет, будет ли пакет отправлен в интернет локально или через другой VPN-узел. Таким образом, смена направления выхода не всегда требует замены клиентского профиля.',
 'Например, для поддерживаемого маршрута туннель клиента может завершаться в Риге, а трафик выходить с московского узла. Межузловая передача является отдельным участком. GRE, используемый в части инфраструктуры, обеспечивает инкапсуляцию, но сам по себе не шифрует пакеты. Дополнительный участок увеличивает задержку и зависимость от состояния узлов.',
 'Сервер может перенаправить только уже полученный трафик; он не изменяет произвольно системные маршруты устройства. Смена выходного IP может прервать существующие TCP-соединения, поэтому результат проверяется на новых соединениях.']),
 ('client-rules', 'Правила на клиенте и персональные сети', [
 'Устройство может принимать решение до отправки пакета в туннель: по домену, диапазону IP-адресов или правилу по умолчанию. В Clash и Shadowrocket DIRECT означает обычное подключение самого устройства, а не выход через ближайший VPN-узел.',
 'В составной конфигурации Clash можно хранить узлы подписки TOLF, собственные шлюзы и скрипт дополнительных правил раздельно. Скрипт обновляется независимо от подписки. Для каждой удалённой локальной сети задаётся свой шлюз; частные ключи собственных шлюзов остаются у пользователя.']),
 ('dns', 'DNS как отдельная служба', [
 'Smart DNS использует шифрованную передачу DNS-запросов (DNS over HTTPS) и политику выбора резолвера. DNS и маршрут IP-пакетов решают разные задачи: шифрование DNS не скрывает весь трафик и не заменяет VPN.',
 'Для диагностики необходимо отдельно проверять использованный резолвер и внешний IP для конкретного назначения. При раздельной маршрутизации один тест IP не характеризует все маршруты устройства.']),
 ('observability', 'Работоспособность и учёт', [
 'При мобильном подключении важны сон устройства и смена сети. IKEv2 поддерживает MOBIKE; OpenConnect использует TLS и, при доступности и согласовании, DTLS для передачи данных. Контроль доступности соединения помогает обнаруживать разрывы, но не гарантирует мгновенного восстановления.',
 'Диагностика различает наличие сеанса, движение пользовательских данных и свежесть информации от узла. Счётчики и учётные события собираются на узлах и передаются в управляющий контур. Пропущенный снимок не доказывает разрыв, а наличие сеанса не доказывает доступность приложения.',
 'При агрегировании трафика по аккаунту важны сбросы счётчиков, завершение сеанса между снимками и отсутствие повторного учёта одного потока на межузловом участке. Определение причины разрыва требует журналов и достаточной детализации; по одним снимкам нельзя доказать сбой DTLS или DPD.']),
 ],
 'input': 'Вход: Рига', 'exit': 'Выход: Москва', 'between': 'Межузловой маршрут',
 'route_caption': 'Пример логического пути. Доступные направления зависят от выбранного подключения и текущей политики.',
 'rule_label': 'Условный пример клиентских правил (Clash/Mihomo)',
 'rule_note': 'HOME и OFFICE обозначают заранее настроенные персональные шлюзы, а TOLF обозначает группу узлов подписки. Это пример структуры правил, а не готовый профиль. Доступ к подсетям зависит от конфигурации шлюзов и перехвата трафика клиентом.',
 'limits_title': 'Границы описания',
 'limits': 'Это описание архитектуры, а не гарантия скорости, доступности или анонимности. Оно не содержит действующих ключей, адресов управления, пользовательских данных или полной эксплуатационной конфигурации. Поддержка конкретной функции зависит от платформы, протокола и версии клиента.',
 'refs': 'Спецификации и документация',
 },
'en': {
 'title': 'TOLF architecture',
 'description': 'Technical documentation for TOLF: control and data planes, connection profiles, routing, DNS and session observability.',
 'lead': 'TOLF Network Suite is a distributed network system. Connection method, ingress, egress, DNS processing and access management are treated as separate concerns. This page describes the implemented principles and their limitations.',
 'updated': 'Architecture description as of December 2026.',
 'control': 'Control plane · London', 'control_detail': 'API, profiles, policies, accounting',
 'control_link': 'Configuration and telemetry',
 'nodes': 'Data plane', 'nodes_detail': 'Riga · Moscow · Saint Petersburg · New York',
 'device': 'Device', 'internet': 'Internet',
 'diagram_caption': 'London manages configuration and receives statistics. VPN nodes handle user VPN traffic; it does not necessarily traverse the control server. This diagram shows logical roles, not the physical topology of every link.',
 'toc': 'Contents',
 'sections': [
 ('control-plane', 'Control plane and data plane', [
 'The control API maintains account, device and desired network policy records, issues profiles and collects statistics. VPN nodes establish tunnels, authenticate connections according to their protocol and apply routing.',
 'Managed IKEv2 profiles use policy versions and application acknowledgements. A change in the account interface and the rules actually applied on a node are not considered the same state. API availability alone does not demonstrate that all VPN nodes are operational.']),
 ('clients', 'Connection and profile lifecycle', [
 'The system uses native VPN clients and existing applications. IKEv2/IPsec is served by strongSwan, AnyConnect/OpenConnect uses ocserv, and WireGuard-family solutions, including AmneziaWG, are supported. Shadowrocket and Clash provide client-side routing over protocols they support.',
 'Installation formats depend on the platform: Apple .mobileconfig, Android strongSwan .sswan, Windows setup packages and scripts, and configurations and subscriptions for rule-based clients. In supported scenarios a single package contains connections to multiple nodes. AnyConnect can use a client certificate. Profiles can be issued and revoked; capabilities vary by client type.']),
 ('routing', 'Separate ingress and egress', [
 'The VPN tunnel terminates at the ingress node. Routing policy on that node determines whether a packet exits locally or is forwarded through another VPN node. Changing the egress direction therefore does not always require replacing the client profile.',
 'For example, on a supported path the client tunnel can terminate in Riga while traffic exits from Moscow. Inter-node forwarding is a separate segment. GRE, used on some infrastructure paths, encapsulates packets but does not encrypt them by itself. Additional segments increase latency and dependencies on node health.',
 'A server can redirect only traffic it has received; it cannot arbitrarily change device-level routes. Changing the egress IP can interrupt existing TCP connections, so results should be verified with new connections.']),
 ('client-rules', 'Client-side rules and personal networks', [
 'The device can make routing decisions before packets enter a tunnel, based on a domain, an IP range or a default rule. In Clash and Shadowrocket, DIRECT means the device’s ordinary connection, not egress through the nearest VPN node.',
 'A composed Clash configuration can keep TOLF subscription nodes, personal gateways and a script with additional rules separate. The script can be updated independently of the subscription. Each remote LAN can be assigned its own gateway; private keys for personal gateways remain with the user.']),
 ('dns', 'DNS as an independent service', [
 'Smart DNS uses encrypted DNS over HTTPS and resolver selection policy. DNS and IP packet routing solve different problems: encrypting DNS does not conceal all traffic and does not replace a VPN.',
 'Diagnostics should independently verify which resolver was used and the external IP for a given destination. With split routing, a single IP test does not characterize all device routes.']),
 ('observability', 'Availability and accounting', [
 'Device sleep and network transitions matter for mobile connections. IKEv2 supports MOBIKE; OpenConnect uses TLS and, when available and negotiated, DTLS for data transfer. Peer liveness checks help detect failures but do not guarantee immediate recovery.',
 'Diagnostics distinguish an existing session, movement of user data and freshness of node reports. Counters and accounting events are collected at nodes and delivered to the control plane. A missing sample does not prove a disconnect, and an existing session does not prove application availability.',
 'Accounting across an account must consider counter resets, sessions ending between samples and avoiding double counting of a flow on inter-node links. Identifying a disconnect cause requires logs with sufficient detail; samples alone cannot prove a DTLS or DPD failure.']),
 ],
 'input': 'Ingress: Riga', 'exit': 'Egress: Moscow', 'between': 'Inter-node path',
 'route_caption': 'Example of a logical path. Available routes depend on the selected connection and active policy.',
 'rule_label': 'Illustrative client-side rules (Clash/Mihomo)',
 'rule_note': 'HOME and OFFICE represent preconfigured personal gateways and TOLF denotes the subscription node group. This illustrates the rule structure, not an installable profile. Subnet access depends on gateway configuration and client traffic interception.',
 'limits_title': 'Scope and limitations',
 'limits': 'This is an architectural description, not a guarantee of speed, availability or anonymity. It does not disclose active keys, management addresses, user data or complete operational configuration. Feature support depends on platform, protocol and client version.',
 'refs': 'Specifications and documentation',
 },
'lv': {
 'title': 'TOLF arhitektūra',
 'description': 'TOLF tehniskā dokumentācija: vadības un datu plaknes, savienojumu profili, maršrutēšana, DNS un sesiju uzraudzība.',
 'lead': 'TOLF Network Suite ir sadalīta tīkla sistēma. Savienojuma veids, ieejas mezgls, izejas virziens, DNS apstrāde un piekļuves pārvaldība ir atsevišķi uzdevumi. Šeit aprakstīti īstenotie principi un to ierobežojumi.',
 'updated': 'Arhitektūras apraksts: 2026. gada decembris.',
 'control': 'Vadības plakne · Londona', 'control_detail': 'API, profili, politikas, uzskaite',
 'control_link': 'Konfigurācija un telemetrija',
 'nodes': 'Datu plakne', 'nodes_detail': 'Rīga · Maskava · Sanktpēterburga · Ņujorka',
 'device': 'Ierīce', 'internet': 'Internets',
 'diagram_caption': 'Londona pārvalda konfigurāciju un saņem statistiku. VPN datplūsmu apkalpo VPN mezgli; tai nav obligāti jāšķērso vadības serveris. Shēma attēlo loģiskās lomas, nevis visu savienojumu fizisko topoloģiju.',
 'toc': 'Saturs',
 'sections': [
 ('control-plane', 'Vadības un datu plaknes', [
 'Vadības API glabā kontu, ierīču un vēlamās tīkla politikas informāciju, izsniedz profilus un apkopo statistiku. VPN mezgli izveido tuneļus, autentificē savienojumus atbilstoši protokolam un piemēro maršrutēšanas noteikumus.',
 'Pārvaldītiem IKEv2 profiliem izmanto politiku versijas un to piemērošanas apstiprinājumus. Izmaiņas konta saskarnē un mezglā faktiski piemērotie noteikumi nav viens un tas pats stāvoklis. API pieejamība pati par sevi nepierāda visu VPN mezglu darbspēju.']),
 ('clients', 'Savienojums un profila dzīves cikls', [
 'Tiek izmantoti sistēmā iebūvētie VPN klienti un esošās lietotnes. IKEv2/IPsec nodrošina strongSwan, AnyConnect/OpenConnect izmanto ocserv; tiek atbalstīti WireGuard saimes risinājumi, tostarp AmneziaWG. Shadowrocket un Clash nodrošina maršrutēšanu klienta pusē ar to atbalstītajiem protokoliem.',
 'Instalēšanas formāti ir atkarīgi no platformas: Apple .mobileconfig, Android strongSwan .sswan, Windows iestatīšanas pakotnes un skripti, konfigurācijas un abonementi klientiem ar maršrutēšanas noteikumiem. Atbalstītajos gadījumos vienā pakotnē ir savienojumi ar vairākiem mezgliem. AnyConnect var izmantot klienta sertifikātu. Profilus var izsniegt un atsaukt; iespējas atšķiras atkarībā no klienta veida.']),
 ('routing', 'Atsevišķi ieejas un izejas mezgli', [
 'VPN tunelis beidzas ieejas mezglā. Tā maršrutēšanas politika nosaka, vai pakete nonāk internetā lokāli vai caur citu VPN mezglu. Tādējādi izejas virziena maiņai ne vienmēr nepieciešams aizstāt klienta profilu.',
 'Piemēram, atbalstītā maršrutā klienta tunelis var beigties Rīgā, bet datplūsma iziet internetā no Maskavas mezgla. Pārsūtīšana starp mezgliem ir atsevišķs posms. Dažos infrastruktūras maršrutos izmantotais GRE nodrošina iekapsulēšanu, bet pats par sevi nešifrē paketes. Papildu posmi palielina aizkavi un atkarību no mezglu darbspējas.',
 'Serveris var pāradresēt tikai saņemto datplūsmu; tas nevar patvaļīgi mainīt ierīces sistēmas maršrutus. Mainot izejas IP adresi, esošie TCP savienojumi var pārtrūkt, tādēļ rezultāts jāpārbauda ar jauniem savienojumiem.']),
 ('client-rules', 'Klienta noteikumi un personīgie tīkli', [
 'Ierīce var izvēlēties maršrutu pirms pakešu nosūtīšanas tunelī pēc domēna, IP adrešu diapazona vai noklusējuma noteikuma. Clash un Shadowrocket DIRECT nozīmē ierīces parasto savienojumu, nevis izeju caur tuvāko VPN mezglu.',
 'Saliktā Clash konfigurācijā TOLF abonementa mezglus, personīgās vārtejas un papildu noteikumu skriptu var glabāt atsevišķi. Skriptu var atjaunināt neatkarīgi no abonementa. Katram attālinātajam lokālajam tīklam var norādīt savu vārteju; personīgo vārteju privātās atslēgas paliek pie lietotāja.']),
 ('dns', 'DNS kā neatkarīgs pakalpojums', [
 'Smart DNS izmanto šifrētus DNS pieprasījumus (DNS over HTTPS) un DNS atrisinātāja izvēles politiku. DNS un IP pakešu maršrutēšana risina atšķirīgus uzdevumus: DNS šifrēšana neslēpj visu datplūsmu un neaizstāj VPN.',
 'Diagnostikā atsevišķi jāpārbauda izmantotais DNS atrisinātājs un ārējā IP adrese konkrētajam galamērķim. Dalītas maršrutēšanas gadījumā viens IP tests neraksturo visus ierīces maršrutus.']),
 ('observability', 'Darbspēja un uzskaite', [
 'Mobilajiem savienojumiem nozīmīgs ir ierīces miega režīms un tīkla maiņa. IKEv2 atbalsta MOBIKE; OpenConnect izmanto TLS un, ja tas ir pieejams un saskaņots, DTLS datu pārraidei. Savienojuma darbspējas pārbaudes palīdz konstatēt pārtraukumus, taču negarantē tūlītēju atjaunošanos.',
 'Diagnostikā nošķir sesijas esamību, lietotāja datu pārraidi un no mezgla saņemtās informācijas aktualitāti. Skaitītāju rādījumi un uzskaites notikumi tiek apkopoti mezglos un nosūtīti vadības plaknei. Trūkstošs mērījums nepierāda savienojuma pārtrūkšanu, savukārt esoša sesija nepierāda lietotnes pieejamību.',
 'Apkopojot konta datplūsmu, jāņem vērā skaitītāju atiestatīšana, sesiju beigas starp mērījumiem un nepieciešamība nepieļaut vienas plūsmas dubultu uzskaiti starpmezglu posmos. Lai noteiktu pārtraukuma cēloni, vajadzīgi pietiekami detalizēti žurnāli; ar mērījumiem vien nevar pierādīt DTLS vai DPD kļūmi.']),
 ],
 'input': 'Ieeja: Rīga', 'exit': 'Izeja: Maskava', 'between': 'Maršruts starp mezgliem',
 'route_caption': 'Loģiska maršruta piemērs. Pieejamie virzieni ir atkarīgi no izvēlētā savienojuma un aktīvās politikas.',
 'rule_label': 'Klienta noteikumu piemērs (Clash/Mihomo)',
 'rule_note': 'HOME un OFFICE apzīmē iepriekš konfigurētas personīgās vārtejas, TOLF apzīmē abonementa mezglu grupu. Tas ir noteikumu struktūras piemērs, nevis instalējams profils. Piekļuve apakštīkliem ir atkarīga no vārteju konfigurācijas un klienta datplūsmas pārtveršanas.',
 'limits_title': 'Apraksta robežas',
 'limits': 'Šis ir arhitektūras apraksts, nevis ātruma, pieejamības vai anonimitātes garantija. Tajā nav publiskotas aktīvas atslēgas, vadības adreses, lietotāju dati vai pilna ekspluatācijas konfigurācija. Funkciju atbalsts ir atkarīgs no platformas, protokola un klienta versijas.',
 'refs': 'Specifikācijas un dokumentācija',
 }
}

STYLE = '''<style>
.arch-toc{background:#f5f5f7;border:1px solid #d8d8dc;border-radius:12px;padding:14px 20px;margin:24px 0}
.arch-toc strong{display:block;margin-bottom:8px}.arch-toc ul{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px 24px;padding-left:22px;margin:0}
.arch-diagram{margin:20px 0;padding:20px;border:1px solid #d8d8dc;border-radius:14px;background:#f8fafc;color:#1d1d1f}
.arch-control{margin:0 auto;width:min(100%,390px);border:1px solid #b6c4d9;background:#edf2fa;border-radius:10px;padding:12px 16px;text-align:center}
.arch-control small,.arch-node small{display:block;color:#444d5c;font-size:14px;line-height:1.45}
.arch-connector{text-align:center;color:#465b7b;font-size:13px;padding:6px 0}
.arch-flow{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,2fr) auto minmax(0,1fr);align-items:center;gap:8px}
.arch-route{grid-template-columns:minmax(0,1fr) auto minmax(0,1fr) auto minmax(0,1fr) auto minmax(0,1fr)}
.arch-node{padding:10px 8px;border:1px solid #c9cdd5;border-radius:10px;text-align:center;background:white;line-height:1.45;font-size:15px}
.arch-node strong{display:block}.arch-arrow{color:#465b7b;text-align:center;font-size:22px;line-height:1}
.arch-diagram figcaption{font-size:14px;color:#52535b;margin-top:16px;line-height:1.55}
.arch-code{margin:10px 0 16px;padding:16px;background:#f5f5f7;border:1px solid #d8d8dc;border-radius:10px;overflow:auto;font-size:14px;line-height:1.65;white-space:pre}
.arch-rules-label{font-weight:600}.arch-date{font-size:14px;color:#6e6e73}.arch-refs li{padding:3px 0}
@media(max-width:640px){.arch-toc ul{grid-template-columns:1fr}.arch-flow,.arch-route{grid-template-columns:1fr;gap:4px}.arch-arrow{transform:rotate(90deg)}.arch-diagram{padding:14px}.arch-node{font-size:15px}}
</style>'''
RULES = """rules:
  - IP-CIDR,10.20.0.0/24,HOME,no-resolve
  - IP-CIDR,10.30.0.0/24,OFFICE,no-resolve
  - DOMAIN-SUFFIX,example.org,TOLF
  - MATCH,DIRECT"""
REFERENCES = [
 ('https://docs.strongswan.org/docs/latest/features/mobike.html','strongSwan: MOBIKE'),
 ('https://ocserv.gitlab.io/www/technical.html','OpenConnect VPN Server: Technical overview'),
 ('https://wiki.metacubex.one/en/config/rules/','Mihomo: Routing rules'),
 ('https://www.rfc-editor.org/rfc/rfc8484','RFC 8484: DNS Queries over HTTPS'),
]
def render(lang):
    c = COPY[lang]
    urls = {l: f'https://tolf.is/{l}/architecture.html' for l in LANGS}
    url = urls[lang]
    head = f'<title>{escape(c["title"])} | TOLF Network Suite</title><meta name="description" content="{escape(c["description"],quote=True)}"><meta name="robots" content="index,follow"><link rel="canonical" href="{url}">'
    head += ''.join(f'<link rel="alternate" hreflang="{l}" href="{u}">' for l,u in urls.items())
    head += f'<link rel="alternate" hreflang="x-default" href="{urls["en"]}">'
    data = {'@context':'https://schema.org','@type':'TechArticle','headline':c['title'],'description':c['description'],'url':url,'inLanguage':lang,'publisher':{'@type':'Organization','name':'SIA TOLF','url':'https://tolf.is/'}}
    head += '<script type="application/ld+json">'+json.dumps(data,ensure_ascii=False)+'</script>'+STYLE
    p = lambda t: '<p>'+escape(t)+'</p>'
    box = lambda t,d='': '<div class="arch-node"><strong>'+escape(t)+'</strong>'+('<small>'+escape(d)+'</small>' if d else '')+'</div>'
    arrow = '<span class="arch-arrow" aria-hidden="true">→</span>'
    diagram = '<figure class="arch-diagram"><div class="arch-control"><strong>'+escape(c['control'])+'</strong><small>'+escape(c['control_detail'])+'</small></div><div class="arch-connector">↕ '+escape(c['control_link'])+'</div><div class="arch-flow">'+arrow.join([box(c['device']),box(c['nodes'],c['nodes_detail']),box(c['internet'])])+'</div><figcaption>'+escape(c['diagram_caption'])+'</figcaption></figure>'
    route = '<figure class="arch-diagram"><div class="arch-flow arch-route">'+arrow.join([box(c['device']),box(c['input']),box(c['between']),box(c['exit']+' → '+c['internet'])])+'</div><figcaption>'+escape(c['route_caption'])+'</figcaption></figure>'
    content = f'<h1>{escape(c["title"])}</h1><p class="lead">{escape(c["lead"])}</p><p class="arch-date">{escape(c["updated"])}</p>'
    content += '<nav class="arch-toc" aria-label="'+escape(c['toc'],quote=True)+'"><strong>'+escape(c['toc'])+'</strong><ul>'+''.join(f'<li><a href="#{i}">'+escape(t)+'</a></li>' for i,t,_ in c['sections'])+'</ul></nav>'
    for i,t,paragraphs in c['sections']:
        content += f'<section id="{i}"><h2>{escape(t)}</h2>'
        if i=='control-plane': content += diagram
        content += ''.join(p(x) for x in paragraphs)
        if i=='routing': content += route
        if i=='client-rules':
            content += '<p class="arch-rules-label">'+escape(c['rule_label'])+'</p><pre class="arch-code"><code>'+escape(RULES)+'</code></pre>'+p(c['rule_note'])
        content += '</section>'
    content += '<section><h2>'+escape(c['limits_title'])+'</h2>'+p(c['limits'])+'</section>'
    content += '<section><h2>'+escape(c['refs'])+'</h2><ul class="arch-refs">'+''.join(f'<li><a href="{u}">{escape(t)}</a></li>' for u,t in REFERENCES)+'</ul></section>'
    page = document(lang,head,content,urls)
    return page.replace('/segmented-controls.css?v=20261123','/segmented-controls.css?v=20261127-selected-hover')

for lang in LANGS:
    (ROOT/lang/'architecture.html').write_text(render(lang))
# Language-neutral short URL uses the English document, as does the home page.
(ROOT/'architecture').mkdir(exist_ok=True)
(ROOT/'architecture'/'index.html').write_text(render('en'))

ns='http://www.sitemaps.org/schemas/sitemap/0.9'
xhtml='http://www.w3.org/1999/xhtml'
ET.register_namespace('',ns)
ET.register_namespace('xhtml',xhtml)
tree=ET.parse(ROOT/'sitemap.xml')
root=tree.getroot()
for node in list(root):
    if node.find(f'{{{ns}}}loc').text.endswith('/architecture.html'): root.remove(node)
for lang in LANGS:
    node=ET.SubElement(root,f'{{{ns}}}url')
    ET.SubElement(node,f'{{{ns}}}loc').text=f'https://tolf.is/{lang}/architecture.html'
    for alt in (*LANGS,'x-default'):
        ET.SubElement(node,f'{{{xhtml}}}link',rel='alternate',hreflang=alt,href=f'https://tolf.is/{"en" if alt=="x-default" else alt}/architecture.html')
ET.indent(tree,space='  ')
tree.write(ROOT/'sitemap.xml',encoding='UTF-8',xml_declaration=True)
