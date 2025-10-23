# ---------------------------------------------------------
#
#              戦国掲示板 v1.31.0000
#
#      (C) Kats Sakuma, 2002-, All Rights Reserved.
#
#	Library name: cookie.pl
#	Description:
#		Cookieの読み取り・書き込みのためのライブラリ
#	Dependency: setting.pl
#
# ---------------------------------------------------------
#	Update Date		App Version		Description
#	-- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
#	2002/04/16		1.00.0000		新規作成
#
# ---------------------------------------------------------

# --- --- --- サブルーチン

# --- ReadCookie
# --- クッキーを読み取る
#
# 引数: なし
# 返値: クッキー情報のハッシュのリファレンス

sub ReadCookie
{
	my %ret = ();
	my $ref = \%ret;

	my $cookie = $ENV{'HTTP_COOKIE'};
	my @pairs = split ";", $cookie;

	foreach $pair (@pairs){
		($key,$val) = split "=", $pair, 2;
		$key =~ s/ //g;
		if($key eq 'FeudalBBS'){
			@pairs = split ",", $val;
			foreach $pair (@pairs){
				($key,$val) = split ":", $pair, 2;
				$ret{$key} = $val;
			}
			last;
		}
	}
	return $ref;
}


# --- WriteCookie
# --- クッキーを送る
#
# 引数: クッキー情報のハッシュのリファレンス
# 返値: なし

sub WriteCookie
{
	# 引数の取得
	my $ref = $_[0];
	my %cookie = %$ref;
	my $dat = 'Set-Cookie: FeudalBBS=';
	my $exp = gmtime( time + $S_ckmax * 24 * 60 * 60 );

	foreach $k (keys %cookie){
		$dat .= "$k:$cookie{$k},"
	}
	$dat =~ s/\,$//;
	$dat .= ";expires=$exp\n";
	print $dat;
}


# --- ReadSessionCookie
# --- セッションクッキーを読み取る
#
# 引数: なし
# 返値: クッキー情報のハッシュのリファレンス

sub ReadSessionCookie
{
	my %ret = ();
	my $ref = \%ret;

	my $cookie = $ENV{'HTTP_COOKIE'};
	my @pairs = split ";", $cookie;

	foreach $pair (@pairs){
		($key,$val) = split "=", $pair, 2;
		$key =~ s/ //g;
		if($key eq 'FBBS_Session'){
			@pairs = split ",", $val;
			foreach $pair (@pairs){
				($key,$val) = split ":", $pair, 2;
				$ret{$key} = $val;
			}
			last;
		}
	}
	return $ref;
}


# --- WriteSessionCookie
# --- セッションクッキーを送る
#
# 引数: クッキー情報のハッシュのリファレンス
# 返値: なし

sub WriteSessionCookie
{
	# 引数の取得
	my $ref = $_[0];
	my %cookie = %$ref;
	my $dat = 'Set-Cookie: FBBS_Session=';

	foreach $k (keys %cookie){
		$dat .= "$k:$cookie{$k},"
	}
	$dat =~ s/\,$/\n/;
	print $dat;
}


1;

