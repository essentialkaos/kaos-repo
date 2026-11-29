################################################################################

%global crc_check pushd ../SOURCES ; sha512sum -c %{SOURCE100} ; popd

################################################################################

%{!?_without_check: %define _with_check 1}

################################################################################

Summary:        The compression and decompression library
Name:           zlib
Version:        1.3.2
Release:        0%{?dist}
License:        zlib and Boost
Group:          System Environment/Libraries
URL:            https://www.zlib.net

BuildRoot:      %{_tmppath}/%{name}-%{version}-%{release}-root-%(%{__id_u} -n)

Source0:        https://www.zlib.net/%{name}-%{version}.tar.xz

Source100:      checksum.sha512

BuildRequires:  make automake autoconf libtool

Provides:       %{name} = %{version}-%{release}

################################################################################

%description
Zlib is a general-purpose, patent-free, lossless data compression
library which is used by many different programs.

################################################################################

%package devel

Summary:  Header files and libraries for Zlib development
Group:    Development/Libraries

Requires:  %{name} = %{version}-%{release}

%description devel
The zlib-devel package contains the header files and libraries needed
to develop programs that use the zlib compression and decompression
library.

################################################################################

%package static

Summary:  Static libraries for Zlib development
Group:    Development/Libraries

Requires:  %{name}-devel = %{version}-%{release}

%description static
The zlib-static package includes static libraries needed
to develop programs that use the zlib compression and
decompression library.

################################################################################

%package -n minizip

Summary:  Library for manipulation with .zip archives
Group:    System Environment/Libraries

Requires:  %{name} = %{version}-%{release}

%description -n minizip
Minizip is a library for manipulation with files from .zip archives.

################################################################################

%package -n minizip-devel

Summary:  Development files for the minizip library
Group:    Development/Libraries

Requires:  minizip = %{version}-%{release}
Requires:  %{name}-devel = %{version}-%{release}

%description -n minizip-devel
This package contains the libraries and header files needed for
developing applications which use minizip.

################################################################################

%prep
%{crc_check}

%setup -q

iconv -f iso-8859-2 -t utf-8 < ChangeLog > ChangeLog.tmp
mv ChangeLog.tmp ChangeLog

%build
export CFLAGS="%{optflags}"
export LDFLAGS="$LDFLAGS -Wl,-z,relro -Wl,-z,now"

./configure --libdir=%{_libdir} \
            --includedir=%{_includedir} \
            --prefix=%{_prefix}

%{__make} %{?_smp_mflags}

pushd contrib/minizip
  autoreconf --install
  %configure --enable-static=no
  %{__make} %{?_smp_mflags}
popd

%install
rm -rf %{buildroot}

%{make_install}

pushd contrib/minizip
  %{make_install}
  install -m 644 ints.h %{buildroot}%{_includedir}/minizip/
popd

rm -f %{buildroot}%{_libdir}/*.la
rm -f %{buildroot}%{_includedir}/minizip/crypt.h

%check
%if %{?_with_check:1}%{?_without_check:0}
%{__make} check
%endif

%post
/sbin/ldconfig

%postun
/sbin/ldconfig

%post -n minizip
/sbin/ldconfig

%postun -n minizip
/sbin/ldconfig

%clean
rm -rf %{buildroot}

################################################################################

%files
%defattr(-,root,root,-)
%doc README ChangeLog FAQ
%{_libdir}/libz.so.*

%files devel
%defattr(-,root,root,-)
%doc doc/algorithm.txt test/example.c
%{_libdir}/libz.so
%{_libdir}/pkgconfig/zlib.pc
%{_includedir}/zlib.h
%{_includedir}/zconf.h
%{_mandir}/man3/zlib.3*

%files static
%defattr(-,root,root,-)
%doc README
%{_libdir}/libz.a

%files -n minizip
%defattr(-,root,root,-)
%doc contrib/minizip/MiniZip64_info.txt contrib/minizip/MiniZip64_Changes.txt
%{_libdir}/libminizip.so.*

%files -n minizip-devel
%defattr(-,root,root,-)
%dir %{_includedir}/minizip
%{_includedir}/minizip/*.h
%{_libdir}/libminizip.so
%{_libdir}/pkgconfig/minizip.pc

################################################################################

%changelog
* Fri Oct 23 2026 Anton Novojilov <andy@essentialkaos.com> - 1.3.2-0
- Check for negative lengths in crc32_combine functions
- Copy only the initialized window contents in inflateCopy
- Prevent the use of insecure functions without an explicit request
- Add compressBound_z and deflateBound_z functions for large values
- Use atomics to build inflate fixed tables once
- Add --undefined option to ./configure for UBSan checker
- Copy only the initialized deflate state in deflateCopy
- Zero inflate state on allocation
- Add compress_z and uncompress_z functions
- Complete rewrite of cmake support
- Remove untgz from contrib
- Vectorize the CRC-32 calculation on the s390x
- Remove vstudio projects in lieu of cmake-generated projects
- Add zipAlreadyThere() to minizip zip.c to help avoid duplicates
- Add deflateUsed() function to get the used bits in the last byte
- Fix bug in inflatePrime() for 16-bit ints
- Add a "G" option to force gzip, disabling transparency in gzread()
- Return all available uncompressed data on error in gzread.c
- Support non-blocking devices in the gz* routines

* Thu Jan 25 2024 Anton Novojilov <andy@essentialkaos.com> - 1.3.1-0
- Reject overflows of zip header fields in minizip
- Fix bug in inflateSync() for data held in bit buffer
- Add LIT_MEM define to use more memory for a small deflate speedup
- Fix decision on the emission of Zip64 end records in minizip
- Add bounds checking to ERR_MSG() macro, used by zError()
- Neutralize zip file traversal attacks in miniunz
- Fix a bug in ZLIB_DEBUG compiles in check_match()

* Thu Dec 07 2023 Anton Novojilov <andy@essentialkaos.com> - 1.3-0
- Building using K&R (pre-ANSI) function definitions is no longer supported
- Fixed a bug in deflateBound() for level 0 and memLevel 9
- Fixed a bug when gzungetc() is used immediately after gzopen()
- Fixed a bug when using gzflush() with a very small buffer
- Fixed a crash when gzsetparams() is attempted for a transparent write
- Fixed test/example.c to work with FORCE_STORED
- Fixed minizip to allow it to open an empty zip file
- Fixed reading disk number start on zip64 files in minizip
- Fixed a logic error in minizip argument processing

* Thu Oct 27 2022 Anton Novojilov <andy@essentialkaos.com> - 1.2.13-0
- Fix a bug when getting a gzip header extra field with inflateGetHeader().
  This remedies CVE-2022-37434.
- Fix a bug in block type selection when Z_FIXED used. Now the smallest block
  type is selected, for better compression.
- Fix a configure issue that discarded the provided CC definition.
- Correct incorrect inputs provided to the CRC functions. This mitigates a
  bug in Java.
- Repair prototypes and exporting of the new CRC functions.
- Fix inflateBack to detect invalid input with distances too far.

* Thu Oct 27 2022 Anton Novojilov <andy@essentialkaos.com> - 1.2.12-0
- Fix a deflate bug when using the Z_FIXED strategy that can result in
  out-of-bound accesses.
- Fix a deflate bug when the window is full in deflate_stored().
- Speed up CRC-32 computations by a factor of 1.5 to 3.
- Use the hardware CRC-32 instruction on ARMv8 processors.
- Speed up crc32_combine() with powers of x tables.
- Add crc32_combine_gen() and crc32_combine_op() for fast combines.

* Wed Jun 05 2019 Anton Novojilov <andy@essentialkaos.com> - 1.2.11-0
- Initial build for kaos repository
