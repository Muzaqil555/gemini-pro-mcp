# gemini-pro-mcp

[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-muzaqil555-gemini-pro-mcp-9fbbde11/badge.svg)](https://www.tensorblock.co/mcp/servers/github-muzaqil555-gemini-pro-mcp-9fbbde11)

[English](../README.md) · [Türkçe](README.tr.md) · [Русский](README.ru.md) · **Azərbaycanca**

**Google AI Pro abunəliyiniz Claude Code, Gemini CLI, Antigravity, Cursor, Codex, Claude Desktop və Windsurf daxilində.** Gemini 4 Argon, Deep Research, Flow videoları, Gemini Notebooks, Jules və artıq ödədiyiniz planın qalan imkanları, 36-ya qədər MCP aləti kimi. Bir əmrlə qurulur.

Agentə bunu göndərin:

> https://github.com/Muzaqil555/gemini-pro-mcp bunu bura quraşdır.

İlk kod icmalı üçün `agy` ilə Google AI Pro və ya Ultra hesabınıza daxil olun və agentə bunu göndərin:

> Gemini-dən soruş: Python-da qiymət yoxlamasını `if price is None` yerinə `if not price` yazsam, qiyməti 0 olan sifarişə nə olacaq? Bu hal üçün bir test göstər.

Gözlənilən nəticə: yeni şərt pulsuz sifarişi rədd edir. Test sıfır qiymətin qəbul olunduğunu yoxlamalıdır.

[Klientiniz üçün quraşdırma əmri və 30 saniyəlik kod icmalı demosu](../README.md#try-it-in-your-coding-agent)

<p align="center"><img src="demo.gif" alt="Demo: Claude Code-da bir cümlə Bakıda bir gün haqqında 2 dəqiqəlik videoya çevrilir; video Google Flow-da, AI Pro planının kreditləri ilə hazırlanır" width="720"></p>

<p align="center"><img src="demo.svg" alt="Demo: doctor quraşdırmanı yoxlayır, Claude Gemini-dən kod yoxlaması istəyir və Flow kreditlərini oxuyur" width="900"></p>

```bash
uvx gemini-pro-mcp setup
```

Klienti yenidən başladın və ondan `google_pro_benefits` alətini çağırıb lokal faylı hansı alətlə yoxlaya biləcəyinizi soruşun. Bu ilk sınaq internet və API açarı tələb etmir. Sonra `agy` ilə hesabınıza daxil olub Gemini-dən bir fayl haqqında ikinci rəy alın.

Faydalı olsa, bir ⭐ digər AI Pro istifadəçilərinin onu tapmasına kömək edir.

## Niyə

- **Gemini üçün əlavə hesab yoxdur.** `gemini_ask`, `gemini_research` və `gemini_code` Antigravity CLI vasitəsilə AI Pro planınızın limitləri ilə işləyir, ödənişli API açarı ilə yox.
- **Təkcə çat yox, bütün plan.** Deep Research, Google Flow (istənilən uzunluqda video və bütün Flow alətləri), Gemini Notebooks (Audio Overview, test, slaydlar), AI Mode, Jules və Gemini tətbiqi.
- **Kod agentiniz üçün ikinci beyin.** Claude və ya Codex sessiyadan çıxmadan Gemini-dən kod yoxlaması, mənbəli veb araşdırma və ya tapşırıq istəyə bilər.
- **Bir əmrlə qurulur, bir əmrlə yoxlanılır.** `setup` serveri tapdığı bütün klientlərə əlavə edir. `doctor` nəyin işlədiyini göstərir və işləməyəni necə düzəltməyi deyir.
- **Standart olaraq təhlükəsiz.** Gemini faylları sandbox-da oxuyur və `gemini_code` çağırılmasa heç nəyi dəyişmir. Pullu çağırışlar əvvəlcə icazə soruşur. Brauzer alətləri siz açana qədər bağlıdır, server Google parolunuzu heç vaxt görmür.

Agentinizdən belə şeylər istəyin:

> *"`src/auth.py` faylına Gemini-dən ikinci rəy al."*
> *"Flutter 3.47-də nəyin dəyişdiyini mənbələrlə araşdır."*
> *"Flow kreditlərimlə tülkünün qarlı meşədəki səyahəti haqqında 2 dəqiqəlik video düzəlt."*
> *"Bu üç PDF-i Gemini Notebook-a qoy və Audio Overview hazırla."*

## Quraşdırma

1. [uv](https://docs.astral.sh/uv/) quraşdırın.
2. Gemini alətləri üçün [Antigravity CLI](https://antigravity.google) quraşdırın, `agy` əmrini bir dəfə işə salın və Google AI Pro hesabınızla daxil olun.
3. Bu əmri işə salın:

```bash
uvx gemini-pro-mcp setup
```

`setup` kompüterinizdə Claude Code, Codex, Antigravity CLI və Gemini CLI-ni tapır, serveri hər birinə əlavə edir və nəyin işlədiyini yoxlayır. Sonra klientləri yenidən başladın.

- `--browser`: Flow, Gemini tətbiqi, AI Mode və Notebook alətlərini də açır. Sonra `uvx gemini-pro-mcp flow-login` əmrini bir dəfə işə salıb açılan pəncərədə Google-a daxil olun.
- `--auto-approve`: pullu alətlər soruşmadan işləyir.
- `--dry-run`: heç nəyi dəyişmədən nə ediləcəyini göstərir.

Sonradan yoxlamaq üçün:

```bash
uvx --from "gemini-pro-mcp[flow]" gemini-pro-mcp doctor --flow
```

Media alətləri (`video_generate`, `image_generate`) üçün [Google AI Studio](https://aistudio.google.com/apikey)-dan API açarı lazımdır. Onu `~/.config/gemini-pro-mcp/.env` faylına `GEMINI_API_KEY=...` kimi yazın.

## Ətraflı

Bütün alətlər, qiymətlər, ayarlar və Flow bölməsi [ingiliscə README](../README.md)-dədir. Töhfə vermək istəyirsinizsə, [CONTRIBUTING.md](../CONTRIBUTING.md)-yə və [`good first issue`](https://github.com/Muzaqil555/gemini-pro-mcp/labels/good%20first%20issue) etiketli issue-lara baxın. Suallar üçün [Discussions](https://github.com/Muzaqil555/gemini-pro-mcp/discussions) açıqdır.

Bu müstəqil açıq mənbəli layihədir, Google və ya Anthropic ilə əlaqəsi yoxdur. Flow alətləri Google-un saytını avtomatlaşdırır, bu, Google-un qaydaları ilə ziddiyyət təşkil edə bilər. Öz riskinizlə istifadə edin. Lisenziya: [MIT](../LICENSE).
