#! /usr/local/bin/perl

# ---------------------------------------------------------
#
#              戦国掲示板 v1.31.0000
#
#      (C) Kats Sakuma, 2002-, All Rights Reserved.
#
#	Program name: makelog.cgi
#	Description:
#		ログファイル作成のためのプログラム
#
# ---------------------------------------------------------
#	Update Date		App Version		Description
#	-- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
#	2002/05/06		1.00.0000		新規作成
#	2002/07/06		1.00.2000		作成されるログファイルのパーミッションを
#									666に設定するよう修正
#	2002/11/23		1.20.0000		投稿者名が読みやすい色になるよう修正
#
# ---------------------------------------------------------

# --- --- --- Perl バージョン要求
require 5.004;

# --- --- --- ライブラリパス
use lib 'lib';

# --- --- --- インクルード

require 'cgi-lib.pl';
require 'filerw.pl';
require 'cookie.pl';
require 'message.pl';
require 'mente.pl';
require 'setting.pl';
require 'time.pl';

# --- --- --- メインルーチン

# フォームデータの取得
&ReadParse(*inpt);

# 共通チェック
&CheckValid(1);

# ファイル名適正チェック
unless($inpt{'file'} =~ /^\w+$/){
	&ShowError(601, 'index.cgi');
}

# データ作成
$tm = &FormatTime(time());

%nmclrs = ('default' => '',
			'#000000' => '#FFFFFF',
			'#CC0000' => '#FFFFFF',
			'#00CC00' => '',
			'#0000CC' => '#FFFFFF',
			'#FFCC00' => '',
			'#990099' => '#FFFFFF',
			'#009999' => '',
			'#800000' => '#FFFFFF',
			'#000080' => '#FFFFFF',
			'#808080' => '#FFFFFF',
			'#FF8099' => '',
			'#FF8030' => '');

# ログ作成実行
# ファイルオープン
open LOGFILE, ">$inpt{'file'}\.html";
chmod 0666, ($inpt{'file'} . '.html');
eval{ flock(LOGFILE, 2); };

# 書き込み
# 書き込み 01 --- --- --- 
print LOGFILE <<"__HTML01__";
<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 4.01 Transitional//EN">
<html>
<head>
<META http-equiv="Content-Type" content="text/html; charset=Shift_JIS">
<META http-equiv="Content-Script-Type" content="JavaScript1.1">
<META http-equiv="Content-Style-Type" content="text/css">
<script language="JavaScript">
<!--
if(navigator.appName == 'Netscape' ){
	document.write('<link rel="STYLESHEET" href="sengoku_ns.css">');
}else{
	document.write('<link rel="STYLESHEET" href="sengoku.css">');
}
//-->
</script>
<title>戦国掲示板【ログファイル】</title>
</head>
<body>

<div align="center">
<h4>ログファイル（$tm 作成）</h4>
<table width="600" border="0" cellspacing="0" cellpadding="15" >
	<tr>
		<td width="600" bgcolor="#FFFFFF">
__HTML01__
# --- --- --- 書き込み 01 ここまで

# 全親レス取得
@resdat = &QueryRecord('dat/log.cgi', '1', '0');

# レス出力ループ
foreach $res (reverse @resdat){
	# 配列化
	@rd = split("\t", $res);
	# データ編集
	$tm = &FormatTime($rd[4]);
	$em = ($rd[5] eq '')?'':'<a href="mailto:' . $rd[5] . '">メール</a>';
	$hp = ($rd[6] eq '')?'':'<a href="' . $rd[6] . '" target="_blank">HP</a>';
	$nmc = $nmclrs{$rd[8]};

	if( $rd[2] == 0 ){
		# システムメッセージでない場合
		# 書き込み 02 --- --- ---
		print LOGFILE <<"__HTML02__";
				<table width="450" class="res" cellpadding="5" cellspacing="0" style="border-color: $rd[8]">
					<tr>
						<td colspan="2" width="250">[$rd[0]]<em>$rd[7]</em>
						</td>
						<td width="200" align="right"><span class="sm">$tm</span>
						</td>
					</tr>
					<tr>
						<td colspan="2" width="250" bgcolor="$rd[8]" style="color:$nmc">$rd[3]
						</td>
						<td width="200" align="right" bgcolor="$rd[8]" style="color:$nmc">
						$em　　
						$hp
						</td>
					</tr>
					<tr>
						<td colspan="3" width="450" style="color:$rd[8]">$rd[9]
						</div>
						</td>
					</tr>
__HTML02__
		# --- --- --- 書き込み 02 ここまで

		# 返信レス取得
		@children = &QueryRecord('dat/log.cgi', '0', $rd[0]);

		# 返信表示ループ
		foreach $child (@children){
			# 配列化
			@cd = split("\t", $child);
			# 親レスは除外
			if( $cd[1] == 0 ){ next; }
			# データ編集
			$ctm = &FormatTime($cd[4]);
			$cem = ($cd[5] eq '')?'':'<a href="mailto:' . $cd[5] . '">メール</a>';
			$chp = ($cd[6] eq '')?'':'<a href="' . $cd[6] . '" target="_blank">HP</a>';
			$cnmc = $nmclrs{$cd[8]};

			# 書き込み 03 --- --- ---
			print LOGFILE <<"__HTML03__";
					<tr>
						<td width="50" rowspan="3">&nbsp;</td>
						<td width="200"><em>$cd[7]</em>
						</td>
						<td width="200" align="right"><span class="sm">$ctm</span>
						</td>
					</tr>
					<tr>
						<td width="250" bgcolor="$cd[8]" style="color:$cnmc">$cd[3]
						</td>
						<td width="200" align="right" bgcolor="$cd[8]" style="color:$cnmc">
						$cem　　
						$chp
						</td>
					</tr>
					<tr>
						<td colspan="2" width="400" style="color:$cd[8]">$cd[9]
						</td>
					</tr>
__HTML03__
		# --- --- --- 書き込み 03 ここまで
		}
		print LOGFILE "\t\t\t\t<\/table><br>\n";

	}else{
		# システムメッセージの場合
		# 書き込み 04 --- --- ---
		print LOGFILE <<"__HTML04__";
				<table width="450" class="res" cellpadding="5" cellspacing="0" style="border-color: #99FF99">
					<tr>
						<td colspan="2" width="250">&nbsp;
						</td>
						<td width="200" align="right"><span class="sm">$tm</span>
						</td>
					</tr>
					<tr>
						<td colspan="3" width="450">$rd[9]
						</td>
					</tr>
				</table><br>
__HTML04__
		# --- --- --- 書き込み 04 ここまで
	}
}

# 書き込み 05 --- --- ---
print LOGFILE <<'__HTML05__';
		</td>
	</tr>
</table>
</div>

<hr>
<address><p>戦国掲示板 Feudal BBS ver.1.31 &copy;
<a href="mailto:aroha@kats.cx">Kats Sakuma</a>, 2002</p>
<a href="http://aroha.kats.cx/" target="_blank">
<img src="images/banner.gif" width="200" height="40" alt="あろはわーくす"></a>
</address>

</body>
</html>
__HTML05__
# --- --- --- 書き込み 05 ここまで

close LOGFILE;

# メッセージ出力
$mssg = "<p>ログファイル<em>$inpt{'file'}\.html<\/em>を出力しました。</p><p><a href=\"$S_locatedir$inpt{'file'}\.html\">ファイルを開く<\/a><\/p>";
&ShowMessage('ログファイル出力完了', $mssg, 'index.cgi');

exit;

