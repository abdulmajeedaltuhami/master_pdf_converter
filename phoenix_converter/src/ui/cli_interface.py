"""
واجهة سطر الأوامر التفاعلية (Interactive CLI Interface)
تستخدم Rich لإنشاء واجهة مستخدم غنية وتفاعلية

الكاتب: الأب الروحي ورفيق الدرب
"""

from typing import Optional, Dict, Any
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.text import Text


console = Console()


def run_interactive_cli() -> Optional[Dict[str, Any]]:
    """
    تشغيل واجهة المستخدم التفاعلية
    
    Returns:
        قاموس يحتوي على مدخلات المستخدم أو None إذا تم الإلغاء
    """
    
    console.clear()
    
    # عرض ترحيبي
    welcome_panel = Panel(
        Text(
            "🦅 Phoenix PDF Converter\n\n"
            "رفيقك في رحلة تحويل المستندات\n\n"
            "الإصدار 1.0 - المستوى الأساسي",
            justify="center",
            style="bold magenta"
        ),
        title="[bold green]مرحباً بك[/bold green]",
        border_style="green",
        padding=(1, 2)
    )
    console.print(welcome_panel)
    console.print()
    
    # السؤال الأول: مسار ملف PDF
    while True:
        pdf_path = Prompt.ask(
            "[bold cyan]أدخل مسار ملف PDF[/bold cyan]",
            default=""
        )
        
        if not pdf_path:
            console.print("[red]❌ يجب إدخال مسار الملف[/red]")
            continue
        
        path_obj = Path(pdf_path)
        if not path_obj.exists():
            console.print(f"[red]❌ الملف غير موجود: {pdf_path}[/red]")
            continue
        
        if not path_obj.suffix.lower() == '.pdf':
            console.print(f"[red]❌ الملف يجب أن يكون بصيغة PDF[/red]")
            continue
        
        break
    
    console.print(f"[green]✅ الملف المقبول: {pdf_path}[/green]")
    console.print()
    
    # السؤال الثاني: وضع العربية
    arabic_panel = Panel(
        "[bold yellow]هل يحتوي الملف على نصوص عربية؟[/bold yellow]\n\n"
        "1️⃣  [cyan]لا / إنجليزي فقط (LTR)[/cyan]\n"
        "    → أسرع معالجة، لا حاجة لمعالجة خاصة\n\n"
        "2️⃣  [cyan]نعم / عربي أو هجين (RTL/Mixed)[/cyan]\n"
        "    → تفعيل معالج RTL والعربية\n\n"
        "[dim]ملاحظة: اختر 'نعم' إذا كان هناك أي نص عربي حتى لو كان بسيطاً[/dim]",
        title="[bold blue]اللغة والاتجاه[/bold blue]",
        border_style="blue"
    )
    console.print(arabic_panel)
    
    while True:
        arabic_choice = Prompt.ask(
            "[bold cyan]اختر (1 أو 2)",
            choices=["1", "2"],
            default="1"
        )
        
        if arabic_choice in ["1", "2"]:
            break
        console.print("[red]❌ اختر 1 أو 2 فقط[/red]")
    
    arabic_mode = (arabic_choice == "2")
    console.print(
        f"[green]✅ وضع العربية: {'مفعل 🇸🇦' if arabic_mode else 'معطل 🇬🇧'}[/green]"
    )
    console.print()
    
    # السؤال الثالث: صيغة الإخراج
    export_panel = Panel(
        "[bold yellow]اختر صيغة الإخراج المطلوبة:[/bold yellow]\n\n"
        "1️⃣  [cyan]TXT[/cyan] - نص بسيط، مناسب للقراءة السريعة\n"
        "2️⃣  [cyan]Markdown[/cyan] - مع تنسيق أساسي للعناوين والفقرات\n"
        "3️⃣  [cyan]JSON[/cyan] - هيكلية مع بيانات وصفية (موصى به)\n\n"
        "[dim]ملاحظة: صيغ Excel و Word قادمة في الإصدارات القادمة[/dim]",
        title="[bold blue]صيغة الإخراج[/bold blue]",
        border_style="blue"
    )
    console.print(export_panel)
    
    while True:
        format_choice = Prompt.ask(
            "[bold cyan]اختر (1-3)",
            choices=["1", "2", "3"],
            default="3"
        )
        
        if format_choice in ["1", "2", "3"]:
            break
        console.print("[red]❌ اختر من 1 إلى 3[/red]")
    
    format_map = {"1": "txt", "2": "md", "3": "json"}
    output_format = format_map[format_choice]
    console.print(f"[green]✅ صيغة الإخراج: {output_format.upper()}[/green]")
    console.print()
    
    # السؤال الرابع: مجلد الإخراج
    output_dir = Prompt.ask(
        "[bold cyan]مجلد الإخراج",
        default="output"
    )
    
    console.print(f"[green]✅ مجلد الإخراج: {output_dir}[/green]")
    console.print()
    
    # ملخص المدخلات
    summary_panel = Panel(
        f"[bold]ملخص العملية:[/bold]\n\n"
        f"📄 الملف: [cyan]{Path(pdf_path).name}[/cyan]\n"
        f"🌍 اللغة: [cyan]{'عربي/هجين' if arabic_mode else 'إنجليزي'}[/cyan]\n"
        f"📤 الصيغة: [cyan]{output_format.upper()}[/cyan]\n"
        f"📁 المجلد: [cyan]{output_dir}[/cyan]\n\n"
        "[bold green]اضغط Enter للبدء...[/bold green]",
        title="[bold magenta]الملخص[/bold magenta]",
        border_style="magenta"
    )
    console.print(summary_panel)
    
    # تأكيد أخير
    console.print()
    if not Confirm.ask("[bold]هل تريد المتابعة؟[/bold]", default=True):
        console.print("[yellow]⚠️  تم إلغاء العملية[/yellow]")
        return None
    
    # إرجاع البيانات
    return {
        'pdf_path': str(path_obj.absolute()),
        'arabic_mode': arabic_mode,
        'output_format': output_format,
        'output_dir': output_dir
    }
