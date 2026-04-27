Name:           perl-IO-HTML
Version:        1.004
Release:        1%{?dist}

Summary:        Открытие HTML с автоопределением кодировки / Open HTML files with automatic charset detection
# examples/detect-encoding.pl: Public Domain
License:        (GPL-1.0-or-later OR Artistic-1.0-Perl) AND LicenseRef-Public-Domain
URL:            https://metacpan.org/release/IO-HTML
Source0:        https://cpan.metacpan.org/authors/id/C/CJ/CJM/IO-HTML-%{version}.tar.gz

# Не используем /usr/bin/env в shebang (требование детерминизма и политики пакетов)
Patch0:         https://src.fedoraproject.org/rpms/perl-IO-HTML/raw/rawhide/f/IO-HTML-1.004-Normalize-a-shebang.patch

BuildArch:      noarch

# --- Метаданные НАЙС.ОС ---
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
Packager:       ООО "НАЙС СОФТ ГРУПП" <niceos@ncsgp.ru>
Group:          Development/Libraries
BugURL:         https://niceos.ru/package/%{name}

# ================= Build =================
BuildRequires:  coreutils
BuildRequires:  make
BuildRequires:  perl
BuildRequires:  perl(ExtUtils::MakeMaker) >= 6.76
BuildRequires:  perl(strict)
BuildRequires:  perl(warnings)

# ================= Run-time =================
BuildRequires:  perl(Carp)
BuildRequires:  perl(Encode) >= 2.10
BuildRequires:  perl(Exporter) >= 5.57

# ================= Tests =================
BuildRequires:  perl(File::Temp)
BuildRequires:  perl(Scalar::Util)
BuildRequires:  perl(Test::More) >= 0.88

%description
IO::HTML — модуль для удобного открытия HTML-файлов с автоматическим
определением кодировки. Он использует алгоритм «sniffing» кодировки из HTML5,
что помогает корректно читать документы с неявной или некорректно заданной
кодировкой.

IO::HTML provides a convenient way to open HTML files while automatically
detecting their encoding. It follows the HTML5 encoding sniffing algorithm,
which helps to handle documents with missing or unreliable charset metadata.

%package tests
Summary:        Тесты для %{name} / Tests for %{name}
BuildArch:      noarch
Requires:       %{name} = %{?epoch:%{epoch}:}%{version}-%{release}
Requires:       perl(Test::Harness)

%description tests
Набор тестов из %{name}. Запуск:
"%{_libexecdir}/%{name}/test".

Tests shipped with %{name}. Execute them with:
"%{_libexecdir}/%{name}/test".

%prep
%setup -q -n IO-HTML-%{version}
%patch -P0 -p1

# Помогаем генераторам распознать perl-скрипты тестов (shebang + исполняемый бит)
for F in t/*.t; do
    %{__perl} -i -MConfig -ple \
      'print $Config{startperl} if $. == 1 && !s{\A#!\s*perl}{$Config{startperl}}' "$F"
    chmod 0755 "$F"
done

%build
%{__perl} Makefile.PL INSTALLDIRS=vendor NO_PACKLIST=1 NO_PERLLOCAL=1
%{make_build}

%install
%{make_install}

# Устанавливаем тесты в libexec, чтобы их можно было запускать после установки пакета
install -d %{buildroot}%{_libexecdir}/%{name}
cp -a t %{buildroot}%{_libexecdir}/%{name}

# META.json иногда нужен тестам/диагностике — кладём рядом с тестовым набором
cp -a META.json %{buildroot}%{_libexecdir}/%{name}/

cat > %{buildroot}%{_libexecdir}/%{name}/test <<'EOF'
#!/bin/sh
cd %{_libexecdir}/%{name} && exec prove -I . -j "$(getconf _NPROCESSORS_ONLN 2>/dev/null || echo 1)"
EOF
chmod 0755 %{buildroot}%{_libexecdir}/%{name}/test

%perl_process_packlist
%perl_gen_filelist

%{_fixperms} -c %{buildroot}

%check
%{make_build} test

%files  -f %{name}.files
%license LICENSE
%doc Changes examples README

%files tests
%{_libexecdir}/%{name}

%changelog
* Mon Mar 31 2025 Stanislav Belikov <sbelikov@ncsgp.ru> - 1.004-1
- Первая сборка для NiceOS