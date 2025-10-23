#! /usr/local/bin/perl

# ---------------------------------------------------------
#
#              戦国掲示板 v1.31.0000
#
#      (C) Kats Sakuma, 2002-, All Rights Reserved.
#
#	Program name: reguser.cgi
#	Description:
#		参加登録処理のためのプログラム
#
# ---------------------------------------------------------
#	Update Date		App Version		Description
#	-- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
#	2002/05/05		1.00.0000		新規作成
#	2002/06/10		1.00.1000		ログ消失バグの修正
#
# ---------------------------------------------------------

# --- --- --- Perl バージョン要求
require 5.004;

# --- --- --- ライブラリパス
use lib 'lib';

# --- --- --- インクルード
require 'cgi-lib.pl';
require 'setting.pl';
require 'userreg.pl';
require 'message.pl';
require 'filerw.pl';
require 'logrw.pl';

# --- --- --- メインルーチン

# フォームデータの取得
&ReadParse(*inpt);				# un, pw1, pw2, chrn1, chrn2, chrimg, ciurl, lord

# メソッドチェック
if( $ENV{'REQUEST_METHOD'} ne 'POST' ){
	# POST（フォームからの入力）でない場合
	&ShowError(104, 'join.cgi');
}

# 重複登録チェック
@chkdat = ($inpt{'un'}, $inpt{'chrn1'}, $inpt{'chrn2'});
$chkdp = &CheckDupli(\@chkdat, 1);
if( $chkdp > 0 ){
	# 重複あり
	&ShowError(300 + $chkdp, 'join.cgi');
}

# データチェック
if($inpt{'chrimg'} eq '0'){
	# オリジナル画像の場合
	unless($inpt{'ciurl'} =~ m@^http\://.+/.+(\.jpg|\.jpeg|\.png|\.gif)$@){
		# URLチェック
		&ShowError(106, 'join.cgi');
	}
	$img = $inpt{'ciurl'};
	$imgurl = $img;
}else{
	$img = $inpt{'chrimg'};
	$imgurl = sprintf("images\/prt_%02d\.gif", $img);
}

# 登録実行
@usrdat = ($inpt{'un'}, &EncryptPass($inpt{'pw1'}), 
			$inpt{'chrn1'}, $inpt{'chrn2'}, $img, $inpt{'lord'});
&AddUser(\@usrdat);

# 表示用データ取得
@ldat = &ReadRecord('dat/chr.cgi', '0', $inpt{'lord'});

# システムメッセージ出力
@sysmsg = ('','0','1','',time(),'','','','',"<em>$inpt{'chrn1'}$inpt{'chrn2'}<\/em>が<em>$ldat[4]$ldat[5]<\/em>に仕官しました。");
&WriteLog(\@sysmsg);

# 完了画面出力
$title = '参加登録完了';
$mssg = <<"__MESSAGE__";
<p>下記の内容で参加登録しました。</p>
<table width="550" border="0" cellspacing="0" cellpadding="5" class="form">
	<tr>
		<td width="150">お名前</td>
		<td width="400">$inpt{'un'}</td>
	</tr>
	<tr>
		<td width="150">武将名</td>
		<td width="400">$inpt{'chrn1'}&nbsp;$inpt{'chrn2'}
		</td>
	</tr>
	<tr>
		<td width="150" valign="top">武将イメージ</td>
		<td width="400">
			<img src="$imgurl" width="100" height="100">
		</td>
	</tr>
	<tr>
		<td width="150">所属大名</td>
		<td width="400">$ldat[4]$ldat[5]
		</td>
	</tr>
</table>
__MESSAGE__

&ShowMessage($title, $mssg, 'index.cgi');

exit;

