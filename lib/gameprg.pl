# ---------------------------------------------------------
#
#              戦国掲示板 v1.31.0000
#
#      (C) Kats Sakuma, 2002-, All Rights Reserved.
#
#	Library name: gameprg.pl
#	Description:
#		ゲーム進行処理のためのライブラリ
#	Dependency: filerw.pl
#	            setting.pl
#	            datarw.pl
#
# ---------------------------------------------------------
#	Update Date		App Version		Description
#	-- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
#	2002/04/24		1.00.0000		新規作成
#	2002/09/08		1.00.3000		大名出奔時の、領国や家臣の
#									所属変更処理を追加
#	2002/09/18		1.01.0000		大名の書き込み時処理に
#									戦力加算を追加
#	2002/09/26		1.10.0000		1.NPC武将レス機能の追加に伴なう
#									ユーザ進行処理の変更
#									2.戦略進行の領国開発と軍備増強の
#									増加量を変更
#									3.戦略進行の合戦時にキャラクタどうし
#									の会話文を追加
#	2002/10/02		1.10.2000		1.戦略進行時、領国なしの大名が開発
#									をしてしまうバグの修正
#									2.合戦時会話の誤りを修正
#	2002/11/23		1.20.0000		1.サーバのタイムゾーンに依存しないよう修正
#									2.イベントメッセージの文字化けを修正
#
# ---------------------------------------------------------

# --- --- --- モジュール
use Time::Local;

# --- --- --- グローバル定数
@clsname = ('', '足軽','組頭','侍大将','部将','重臣','大名');

# --- --- --- サブルーチン

# --- GetProgressCount
# --- 進行処理の回数を取得する
#
# 引数: なし
# 返値: 処理日時の配列

sub GetProgressCount
{
	# ファイルから前回参照日時を取得
	my @ls = &ReadFile('dat/game.cgi');
	# 現在時刻を取得
	my $crt = time();

	# 配列に変換
	if($ls[0] == 0 ){ $ls[0] = $crt; }
	my @lsp = gmtime($ls[0] + (9 * 3600));
	my @crp = gmtime($crt + (9 * 3600));

	# 進行時刻を求める
	$lsp[0] = 0;
	$lsp[1] = 0;
	$lsp[2] = $S_prghour;
	$crp[0] = 0;
	$crp[1] = 0;
	$crp[2] = $S_prghour;

	my $lsb = timegm(@lsp) - (9 * 3600);
	my $crb = timegm(@crp) - (9 * 3600);

	# 差を求める
	my $difsec = $crb - $lsb;
	my $cnt = int($difsec / (24 * 3600)) - 1;

	# 進行時刻前後による修正
	if( $ls[0] < $lsb ){
		$cnt++;
		$start = $lsb;
	}else{
		$start = $lsb + (24 * 3600);
	}
	if( $crb < $crt ){
		$cnt++;
	}

	my @ret = ();

	for($i=0; $i<$cnt; $i++){
		my $bf = $start + ($i * 24 * 3600);
		push @ret, $bf;
	}
	return @ret;
}


# --- ProceedUser
# --- ユーザ進行処理を実行する
#
# 引数: ユーザ名
# 返値: 進行メッセージ

sub ProceedUser
{
	# 引数の取得
	my $uname = $_[0];
	# 返値の初期化
	my $ret = '<div><span class="sm">お知らせ：<br>';
	# 変数の初期化
	my @newdat = ('') x 15;
	my @clsbar = (0,9,24,44,69,99);

	my @chrdat = ();
	if($uname =~ /^NPC\t/){
		# IDの取得
		my @npc = split("\t", $uname);
		# NPC武将の場合
		@chrdat = &ReadRecord('dat/chr.cgi', '0', $npc[1]);
	}else{
		# ユーザ武将の場合
		# ユーザデータの取得
		my @usrdat = &ReadRecord('dat/users.cgi', '1', $uname);
		# 未登録ユーザは除外
		if($#usrdat < 0){ return ''; }
		# 武将データの取得
		@chrdat = &ReadRecord('dat/chr.cgi', '0', $usrdat[3]);
	}
	# 更新データに元の武将データをコピー
	@newdat = @chrdat;
	# 該当がない場合はエラー
	if($#chrdat < 0){
		# ユーザ情報を削除してからエラー表示
		&DelRecord('dat/users.cgi', '0', $usrdat[0]);
		&ShowError(201);
	}

	# 身分別分岐
	if($chrdat[2] == 6){
		# 大名
		# 戦力増強
		@newdat = &IncreaseForce(\@newdat);
		# 武将レコード更新
		&RenewRecord('dat/chr.cgi', '0', $newdat[0], '', \@newdat);
		# 実力加算・出世チェックはスキップ
		return '';
	}elsif($chrdat[2] > 3){
		# 部将～重臣
		# 戦力増強
		@newdat = &IncreaseForce(\@newdat);
	}

	# 実力値加算
	$newdat[3]++;
	$ret .= "$chrdat[4]$chrdat[5]の実力値が$newdat[3]になりました。";
	# 出世チェック
	if($newdat[3] > $clsbar[$chrdat[2]]){
		# 身分加算
		$newdat[2]++;
		if($newdat[2] == 6){
			# 大名になったときデフォルトデータ作成
			# （所属・重点政策・目標）
			$newdat[7] = $chrdat[0];
			$newdat[9] = 1;
			my @nbs = &GetNeighbor($newdat[0]);
			$newdat[10] = $nbs[int(rand($#nbs + 1))];
			$ret .= "<br>$chrdat[4]$chrdat[5]は大名となり独立しました。"
		}else{
			$ret .= "<br>$chrdat[4]$chrdat[5]が$clsname[$newdat[2]]に昇格しました。"
		}
		if($newdat[2] == 4){
			# 部将になったときデフォルトデータ作成
			# （重点兵科）
			$newdat[8] = 1;
		}
	}

	# 武将レコード更新
	&RenewRecord('dat/chr.cgi', '0', $newdat[0], '', \@newdat);

	return $ret . '</span></div>';
}


# --- ProceedTactics
# --- 進行処理を実行する
#
# 引数: なし
# 返値: システムメッセージ

sub ProceedTactics
{
	# ソート済み大名レコードの取得
	my @lords = &ListLords;

	# 返値初期化
	my $ret = '';

	# 全大名実力順ループ
	foreach $lord (@lords){
		# データの配列化
		@ldat = split("\t", $lord);
		# データを再取得
		@ldat = &ReadRecord('dat/chr.cgi', '0', $ldat[0]);

		# 発生確率
		my @op = ('10','10','10');
		$op[$ldat[9] - 1] += 70;
		# 領国なしの場合の修正
		if($ldat[11] eq ''){
			my $dv = $op[0];
			# 開発の確率を他の二つに分配
			$op[0] = '0';
			$op[1] += int($dv / 2);
			$op[2] += int($dv / 2);
		}
		# 発生チェック
		my $chk = int(rand(100)) + 1;

		if( $chk <= $op[0] ){
			# 領国開発
			my @area = &DevelopLand(\@ldat);
			# 石高更新チェック
			my @oldar = &ReadRecord('dat/area.cgi', '0', $area[0]);
			if( int($area[2]) > int($oldar[2]) ){
				# 更新ならログを追加
				my $koku = int($area[2]);
				$ret .= "<p><em>$ldat[4]$ldat[5]<\/em>は<em>$area[1]<\/em>の開発を行い、石高が<em>$koku<\/em>になりました。<\/p>";
			}
			# 国データ更新
			&RenewRecord('dat/area.cgi', '0', $area[0], '', \@area);

		}elsif( $chk <= ($op[0] + $op[1])){
			# 軍備増強
			@ldat = &IncreaseForce(\@ldat, '1');
			# 兵力更新チェック
			my @oldch = &ReadRecord('dat/chr.cgi', '0', $ldat[0]);
			my $trg = 0;
			for($i=12; $i<15; $i++){
				if(int($ldat[$i]) > int($oldch[$i])){
					$trg = $i;
					last;
				}
			}
			# 武将データ更新
			&RenewRecord('dat/chr.cgi', '0', $ldat[0], '', \@ldat);
			if($trg > 0){
				# 更新ならログを追加
				my @typename = ('歩兵','騎馬','鉄砲');
				my $idx = $trg - 11;
				my $type = $typename[$idx - 1];
				my $fcnt = int($ldat[$trg]);
				my $pwr = int(&CalcPower($ldat[0]));
				$ret .= "<p><em>$ldat[4]$ldat[5]<\/em>は軍備の増強を行いました。<br><img src=\"images\/aric_0$idx.gif\"><em>$type<\/em>の部隊数が<em>$fcnt<\/em>になり、<em>$ldat[4]家<\/em>の戦力は<em>$pwr<\/em>になりました。<\/p>";
			}

		}else{
			# 他家攻撃
			# 目標隣接チェック
			my @neig = &GetNeighbor($ldat[0]);
			if((grep { $_ == $ldat[10] } @neig) > 0){
				# 隣接する場合のみ処理
				# 攻撃対象国決定・情報取得
				my @senjo = &GetNeighborLand($ldat[0], $ldat[10]);
				my $sjidx = $senjo[int(rand($#senjo + 1))];
				my @sjinfo = &ReadRecord('dat/area.cgi', '0', $sjidx);
				my @opinfo = &ReadRecord('dat/chr.cgi', '0', $ldat[10]);
				$ret .= "<p><em>$ldat[4]$ldat[5]<\/em>が<em>$sjinfo[1]<\/em>に進軍し、<em>$opinfo[4]$opinfo[5]<\/em>と交戦しました。<br>";

				# 会話部分の作成
				$ret .= &GetWarTalk(\@ldat, \@opinfo);

				# 戦力計算
				my ($pwra, $pwrb) = (&CalcPower($ldat[0]), &CalcPower($ldat[10]));
				# 確率作成
				my $wina = 20 * ($pwra / $pwrb);
				my $winb = 20 * ($pwrb / $pwra);
				my $draw = 100 - ($wina + $winb);
				# 判定
				my $dice = rand(100);
				my $rslt = 0;
				if( $dice < $draw ){
					# 引き分け
					$rslt = 1;
					$ret .= "合戦は<em>引き分け<\/em>に終わり、<em>$ldat[4]軍<\/em>は撤退しました。<br><br>";
				}elsif( $dice < ($draw + $wina)){
					# 攻撃側勝利
					$rslt = 2;
					$ret .= "合戦は<em>$ldat[4]軍<\/em>が勝利し、<em>$sjinfo[1]<\/em>は<em>$ldat[4]家<\/em>の領土となりました。<br><br>";
				}else{
					# 守備側勝利
					$rslt = 3;
					$ret .= "合戦は<em>$opinfo[4]軍<\/em>が勝利し、<em>$ldat[4]軍<\/em>は撤退しました。<br><br>";
				}
				# 被害計算・出力
				my @hglst = &CalcWarResult($ldat[0], $ldat[10], $rslt);
				$ret .= "<em>$ldat[4]軍<\/em>損害：<img src=\"images\/aric_01.gif\">$hglst[0]、<img src=\"images\/aric_02.gif\">$hglst[1]、<img src=\"images\/aric_03.gif\">$hglst[2]<br><em>$opinfo[4]軍<\/em>損害：<img src=\"images\/aric_01.gif\">$hglst[3]、<img src=\"images\/aric_02.gif\">$hglst[4]、<img src=\"images\/aric_03.gif\">$hglst[5]<br><\/p>";
				# 領国リスト更新
				if($rslt == 2){
					&RenewLandList($ldat[0], $ldat[10], $sjidx);
				}
			}
		}

	}

	# 大名レコードの再取得
	@lords = &ListLords;
	# 全大名ループ
	foreach $lord (@lords){
		my $flg = 0;
		# データの配列化
		@ldat = split("\t", $lord);
		if( $ldat[1] == 0 ){
			# NPCの場合
			# 戦略変更チェック
			my $prb = int(rand(100) + 1);
			if($prb > 40){
				# 6割の確率で変更
				if($prb < 71){
					# その中で5割＝開発
					$ldat[9] = 1;
				}elsif($prb < 98){
					# 4割＝軍備
					$ldat[9] = 2;
				}else{
					# 1割＝攻撃
					$ldat[9] = 3;
				}
				$flg = 1;
			}
			# 目標変更チェック
			$prb = int(rand(100) + 1);
			if($prb < 61){
				# 6割の確率で変更
				my @n = &GetNeighbor($ldat[0]);
				$ldat[10] = $n[int(rand($#n + 1))];
				$flg = 1;
			}
		}
		# 目標隣接チェック
		my @nbrs = &GetNeighbor($ldat[0]);
		if((grep { $_ == $ldat[10] } @nbrs) == 0){
			# 目標が隣接していない
			$ldat[10] = $nbrs[int(rand($#nbrs + 1))];
			$flg = 1;
		}

		if($flg == 1){
			# 変更ありのとき更新
			&RenewRecord('dat/chr.cgi', '0', $ldat[0], '', \@ldat);
		}
	}

	# イベント発生チェック
	my %evlst = ('2'=>'0','7'=>'1','12'=>'2','17'=>'3','22'=>'4',
				'27'=>'5','32'=>'6','37'=>'7','42'=>'8','47'=>'9');
	my $evchk = int(rand(50)+1);		# 判定値1～100
	if((grep {$_ == $evchk} keys %evlst) > 0){
		# リストに一致したら実行
		$ret .= &ProceedEvent($evlst{$evchk});
	}

	return $ret;
}


# --- ProceedEvent
# --- イベント処理を行う
#
# 引数: イベントID
# 返値: システムメッセージ

sub ProceedEvent
{
	# 引数の取得
	my $evid = $_[0];
	# 返値の初期化
	my $ret = '';

	SELECT: {
		if($evid == 0){
			# 商人取り引き
			my @lords = &QueryRecord('dat/chr.cgi', '2', '6');
			my $ck = int(rand($#lords+1));
			my @ld = split("\t", $lords[$ck]);
			$ld[14] += 5;
			my $amt = int($ld[14]);
			&RenewRecord('dat/chr.cgi','0',$ld[0],'14',\$ld[14]);
			$ret = "<p><em>$ld[4]$ld[5]<\/em>のもとに堺の商人が訪れ、大量の鉄砲を安く買うことができました。<br><em>$ld[4]$ld[5]<\/em>の<img src=\"images/aric_03.gif\"><em>鉄砲<\/em>が<em>$amt<\/em>になりました。<\/p>";
			last SELECT;
		}
		if($evid == 1){
			# 討伐令
			my @lords = &QueryRecord('dat/chr.cgi', '2', '6');
			my $ck = int(rand($#lords+1));
			my @ld = split("\t", $lords[$ck]);
			my @ngblst = &GetNeighbor($ld[0]);
			foreach $ngbs (@ngblst){
				&RenewRecord('dat/chr.cgi','0',$ngbs,'10',\$ld[0]);
			}
			$ret = "<p>将軍が<em>$ld[4]$ld[5]<\/em>討伐令を発しました。<br>周囲の大名たちが<em>$ld[4]家<\/em>討伐の準備を始めています。<\/p>";
			last SELECT;
		}
		if($evid == 2){
			# 馬揃え
			my @lords = &QueryRecord('dat/chr.cgi', '2', '6');
			my $ck = int(rand($#lords+1));
			my @ld = split("\t", $lords[$ck]);
			my @gens = &QueryRecord('dat/chr.cgi','7',$ld[0]);
			my @gd = ();
			foreach $gen (@gens){
				@gd = split("\t",$gen);
				if($gd[2] > 3){
					$gd[12]++;
					$gd[13]++;
					$gd[14]++;
					&RenewRecord('dat/chr.cgi','0',$gd[0],'',\@gd);
				}
			}
			$ret = "<p><em>$ld[4]$ld[5]<\/em>が馬揃えを行い、その威容は天下に広く知れ渡りました。<br>配下武将の部隊数がそれぞれ増えました。</p>";
			last SELECT;
		}
		if($evid == 3){
			# 不興
			my @gens = &QueryRecord('dat/chr.cgi','2','5');
			if($#gens < 0){ last SELECT; }
			my $ck = int(rand($#gens+1));
			my @gd = split("\t", $gens[$ck]);
			my @ld = &ReadRecord('dat/chr.cgi','0',$gd[7]);
			$gd[2] = 4;
			$gd[3] = 55;
			&RenewRecord('dat/chr.cgi','0',$gd[0],'',\@gd);
			$ret = "<p><em>$gd[4]$gd[5]<\/em>が主君<em>$ld[4]$ld[5]<\/em>の不興を買い、重臣から部将に降格されました。</p>";
			last SELECT;
		}
		if($evid == 4){
			# 飢饉
			my $ldid = int(rand(19)+1);
			my @lddat = &ReadRecord('dat/area.cgi','0',$ldid);
			my $amt = int(rand(15))+10;
			$lddat[2] -= $amt;
			&RenewRecord('dat/area.cgi','0',$ldid,'2',\$lddat[2]);
			$ret = "<p><em>$lddat[1]<\/em>で飢饉が起こりました。<br><em>$lddat[1]<\/em>の生産力が<em>$amt<\/em>下がりました。<\/p>";
			last SELECT;
		}
		if($evid == 5){
			# 抜擢
			my ($tgcls, $wrd) = (0, '');
			if(int(rand(2))){
				$tgcls = 2;
				$wrd = '大抜擢';
			}else{
				$tgcls = 3;
				$wrd = '抜擢';
			}
			my @gens = &QueryRecord('dat/chr.cgi','2',$tgcls);
			if($#gens < 0){ last SELECT; }
			my $ck = int(rand($#gens+1));
			my @gd = split("\t", $gens[$ck]);
			my @ld = &ReadRecord('dat/chr.cgi','0',$gd[7]);
			$gd[2] = 4;
			$gd[3] = 45;
			&RenewRecord('dat/chr.cgi','0',$gd[0],'',\@gd);
			$ret = "<p><em>$gd[4]$gd[5]<\/em>の才能\が主君<em>$ld[4]$ld[5]<\/em>に認められ、部将に$wrdされました。</p>";
			last SELECT;
		}
		if($evid == 6){
			# 豊作
			my $ldid = int(rand(19)+1);
			my @lddat = &ReadRecord('dat/area.cgi','0',$ldid);
			my $amt = int(rand(15))+10;
			$lddat[2] += $amt;
			&RenewRecord('dat/area.cgi','0',$ldid,'2',\$lddat[2]);
			$ret = "<p><em>$lddat[1]<\/em>が豊作になりました。<br><em>$lddat[1]<\/em>の生産力が<em>$amt<\/em>上がりました。<\/p>";
			last SELECT;
		}
		if($evid == 7){
			# 鉱山発見
			my $tpid = int(rand(5)+1);
			my ($typ, $amt) = ('', 0);
			if($tpid == 5){
				$typ = '金鉱';
				$amt = 15;
			}else{
				$typ = '銀鉱';
				$amt = 10;
			}
			my $ldid = int(rand(19)+1);
			my @lddat = &ReadRecord('dat/area.cgi','0',$ldid);
			$lddat[2] += $amt;
			&RenewRecord('dat/area.cgi','0',$ldid,'2',\$lddat[2]);
			$ret = "<p><em>$lddat[1]<\/em>で新たな<em>$typ<\/em>が発見されました。<br><em>$lddat[1]<\/em>の生産力が<em>$amt<\/em>上がりました。<\/p>";
			last SELECT;
		}
		if($evid == 8){
			# 軍馬献上
			my @lords = &QueryRecord('dat/chr.cgi', '2', '6');
			my $ck = int(rand($#lords+1));
			my @ld = split("\t", $lords[$ck]);
			$ld[13] += 5;
			my $amt = int($ld[13]);
			&RenewRecord('dat/chr.cgi','0',$ld[0],'13',\$ld[13]);
			$ret = "<p><em>$ld[4]$ld[5]<\/em>のもとに馬商人が訪れ、大量の軍馬を安く買うことができました。<br><em>$ld[4]$ld[5]<\/em>の<img src=\"images/aric_02.gif\"><em>騎馬<\/em>が<em>$amt<\/em>になりました。<\/p>";
			last SELECT;
		}
		if($evid == 9){
			# 洪水
			my $ldid = int(rand(19)+1);
			my @lddat = &ReadRecord('dat/area.cgi','0',$ldid);
			my @lords = &QueryRecord('dat/chr.cgi','2','6');
			my @buf1 = ();
			my @buf2 = ();
			foreach $lord (@lords){
				@buf1 = split("\t",$lord);
				@buf2 = split(",",$buf1[11]);
				if((grep {$_ == $ldid} @buf2) > 0){
					last;
				}
			}
			$buf1[12] -= int(rand(int($buf1[12] * 0.3)));
			$buf1[13] -= int(rand(int($buf1[13] * 0.3)));
			$buf1[14] -= int(rand(int($buf1[14] * 0.3)));
			&RenewRecord('dat/chr.cgi','0',$buf1[0],'',\@buf1);
			$ret = "<p><em>$lddat[1]<\/em>で洪水が起きました。<br><em>$buf1[4]$buf1[5]<\/em>の部隊に死傷者が出たようです。<\/p>";
			last SELECT;
		}
	}

	return $ret;
}


# --- CalcPower
# --- 大名の戦力値を計算する
#
# 引数: 大名ID
# 返値: 戦力値

sub CalcPower
{
	# 引数の取得
	my $idx = $_[0];

	# 配下全武将レコード取得
	my @gens = &QueryRecord('dat/chr.cgi','7',$idx);

	# 合計初期化
	my $total = 0;

	# 配下全武将ループ
	foreach $gen (@gens){
		# 配列化
		my @gdat = split("\t", $gen);
		# 集計
		$total += (($gdat[12] * 2) + ($gdat[13] * 3) + ($gdat[14] * 5));
	}

	return $total;
}


# --- CalcWealth
# --- 大名の石高を計算する
#
# 引数: 大名ID
# 返値: 石高値

sub CalcWealth
{
	# 引数の取得
	my $idx = $_[0];

	# 大名レコード取得
	my @lord = &ReadRecord('dat/chr.cgi','0',$idx);
	# 領国リスト配列
	my @lands = split(",", $lord[11]);

	# 合計初期化
	my $total = 0;

	# 全領国ループ
	foreach $land (@lands){
		# 石高の取得
		my @area = &ReadRecord('dat/area.cgi','0',$land);
		# 集計
		$total += int($area[2]);
	}

	return $total;
}


# --- GetNeighbor
# --- 隣接する大名の一覧を取得する
#
# 引数: 大名ID
# 返値: 該当する大名IDの配列

sub GetNeighbor
{
	# 引数の取得
	my $idx = $_[0];
	# 返値初期化
	my @ret = ();

	# 大名データの取得
	my @lord = &ReadRecord('dat/chr.cgi', '0', $idx);
	# 領国一覧
	my @lands = split(",", $lord[11]);

	# 国なしの場合、全部が対象
	if( $#lands < 0 ){
		# 全大名レコード
		my @all = &QueryRecord('dat/chr.cgi', '2', '6');
		my @d = ();
		foreach $ld (@all){
			@d = split("\t", $ld);
			if(($d[0] != $idx) && ($d[11] ne '')){
				# 自分と国なし大名は除外
				push @ret, $d[0];
			}
		}
		return @ret;
	}

	# 各国ループ・隣接国リスト作成
	my @buf = ();
	my @bf2 = ();
	my $lst = '';
	my @nblnd = ();
	foreach $land (@lands){
		@buf = &ReadRecord('dat/area.cgi', '0', $land);
		$lst = $buf[3];
		push @nblnd, split(",", $lst);
	}

	# 全大名レコードの取得
	my @lords = &QueryRecord('dat/chr.cgi', '2', '6');
	# 全大名ループ
	my @alord = ();
	my @aland = ();
	foreach $lord (@lords){
		# データ配列化
		@alord = split("\t", $lord);
		# 領国一覧
		@aland = split(",", $alord[11]);
		# 全隣接国ループ
		foreach $nb (@nblnd){
			if(((grep{ $_ eq $nb } @aland) > 0) &&
				((grep{ $_ eq $alord[0] } @ret ) == 0 ) &&
				( $alord[0] != $idx )){
				# 領国に含まれている/まだ追加されていない/自分自身でない/場合
				push @ret, $alord[0];
			}
		}
	}
	return @ret;
}


# --- GetNeighborLand
# --- 大名Aと隣接する大名Bの領国IDを取得する
#
# 引数: 大名AのID,
#       大名BのID,
# 返値: 該当する国IDの配列

sub GetNeighborLand
{
	# 引数の取得
	my ($idxa, $idxb) = @_;

	# 大名データの取得
	my @lorda = &ReadRecord('dat/chr.cgi', '0', $idxa);
	my @lordb = &ReadRecord('dat/chr.cgi', '0', $idxb);
	# 領国一覧
	my @landsa = split(",", $lorda[11]);
	my @landsb = split(",", $lordb[11]);

	# 国なしの場合全部が対象
	if($lorda[11] eq ''){
		return @landsb;
	}

	# 各国ループ・隣接国リスト作成
	my @buf = ();
	my @bf2 = ();
	my $lst = '';
	my @nblnd = ();
	foreach $land (@landsa){
		@buf = &ReadRecord('dat/area.cgi', '0', $land);
		$lst = $buf[3];
		push @nblnd, split(",", $lst);
	}

	my @ret = ();
	# 全隣接国ループ
	foreach $nb (@nblnd){
		if(((grep{ $_ eq $nb } @landsb) > 0) &&
			(grep{ $_ eq $nb } @ret) == 0){
			# 大名Bの領国に含まれている/まだ追加されていない/場合
			push @ret, $nb;
		}
	}
	return @ret;
}


# --- GetWarTalk
# --- 合戦のセリフ部分のHTMLを作成する
#
# 引数: 攻撃側大名データ配列へのリファレンス,
#       守備側大名データ配列へのリファレンス
# 返値: 作成されたHTML文字列

sub GetWarTalk
{
	# 引数の取得
	my ($ref1, $ref2) = @_;
	my @ofcinf = @$ref1;
	my @dfcinf = @$ref2;

	# 会話データ
	# -- 攻撃側
	my @talkof = (
	"今こそ$dfcinf[4]家を攻める好機なり！<br>者ども我に続け！",
	"$dfcinf[4]殿に恨みはないが、これも乱世の定め。<br>いざ、参る！",
	"刃向かう者に容赦はせぬ！<br>$dfcinf[5]、覚悟はよいか？",
	"今日こそ決着をつける時ぞ！<br>$dfcinf[5]の首、いただく！",
	"この一戦に$ofcinf[4]家の命運をかける！",
	"皆のもの！首を挙げれば恩賞は望みのままじゃ！<br>死に物狂いで戦え！",
	"恨むなよ、$dfcinf[5]。<br>恨むなら己の不運を呪うがよい。",
	"この勝負、もらった！");
	# -- 守備側
	my @talkdf = (
	"地の利は我にあり！<br>$ofcinf[5]に目にもの見せてくれようぞ！",
	"よかろう、受けて立つ！",
	"負けるわけにはいかぬ。<br>何としても守り抜くのだ！",
	"人様の土地に土足で入り込むとはなんたる不埒な所業か！<br>まとめてこの地の塵にしてくれるわ！",
	"$ofcinf[5]め、欲に目が眩んだか！<br>返り討ちにしてくれる！",
	"そうやすやすと国を渡すと思うてか、$ofcinf[5]！",
	"一兵たりとも生かして返さぬぞ！<br>覚悟せよ、$ofcinf[5]！",
	"止むを得ぬ。<br>$ofcinf[4]軍を追い払え！");

	# セリフID
	my $sfidof = int(rand($#talkof + 1));
	my $sfiddf = int(rand($#talkdf + 1));

	# 画像パス
	my ($imgof, $imgdf) = ();
	if( $ofcinf[6] =~ /http\:\/\// ){
		$imgof = $ofcinf[6];
	}else{
		$imgof = sprintf("images\/prt_%02d\.gif", $ofcinf[6]);
	}
	if( $dfcinf[6] =~ /http\:\/\// ){
		$imgdf = $dfcinf[6];
	}else{
		$imgdf = sprintf("images\/prt_%02d\.gif", $dfcinf[6]);
	}

	# 返値
	my $ret = "<div style=\"width: 90\%\">"
			. "<img src=\"$imgof\" width=\"100\" height=\"100\" style=\"float:left\" alt=\"$ofcinf[4]$ofcinf[5]\">"
			. "<em>$ofcinf[4]$ofcinf[5]「<\/em>" . $talkof[$sfidof] . "<em>」<\/em><br>"
			. "<img src=\"$imgdf\" width=\"100\" height=\"100\" style=\"float:right\" alt=\"$dfcinf[4]$dfcinf[5]\">"
			. "<em>$dfcinf[4]$dfcinf[5]「<\/em>" . $talkdf[$sfiddf] . "<em>」<\/em><br>"
			. "<\/div>";
	return $ret;
}


# --- CalcWarResult
# --- 合戦の被害を計算し、武将データを更新する
#
# 引数: 攻撃側大名ID,
#       守備側大名ID,
#       結果（1:引き分け, 2:攻撃側勝利, 3:守備側勝利）
# 返値: 被害部隊数の配列（0～2:攻撃側, 3～5:守備側）

sub CalcWarResult
{
	# 引数の取得
	my ($ofid, $dfid, $rslt) = @_;

	my ($i, $j) = (0, 0);
	my ($ofper, $dfper) = (0, 0);
	# 被害率の計算
	if( $rslt == 1 ){
		# 引き分け（双方 5%～15%）
		$ofper = ((int(rand(11)) + 5) / 100);
		$dfper = ((int(rand(11)) + 5) / 100);
	}elsif( $rslt == 2 ){
		# 攻撃勝（攻撃側: 5%～20%、守備側: 10%～30%）
		$ofper = ((int(rand(19)) + 2) / 100);
		$dfper = ((int(rand(21)) + 10) / 100);
	}else{
		# 守備勝（攻撃側: 10%～30%、守備側: 5%～20%）
		$ofper = ((int(rand(21)) + 10) / 100);
		$dfper = ((int(rand(19)) + 2) / 100);
	}

	# 全配下武将リスト作成
	my @ofgens = ();
	my @dfgens = ();
	# 検索フィルタ
	my @offilt = ('', '', '0', '', '', '', '', $ofid, '', '', '', '', '', '', '');
	my @dffilt = ('', '', '0', '', '', '', '', $dfid, '', '', '', '', '', '', '');

	for($i=6; $i>3; $i--){
		# 大名→重臣→部将
		$offilt[2] = $i;
		$dffilt[2] = $i;
		push @ofgens, &FilterRecord('dat/chr.cgi', \@offilt);
		push @dfgens, &FilterRecord('dat/chr.cgi', \@dffilt);
	}

	# 部隊数総計を計算
	my @buf = ();
	my @oftotal = ('0') x 3;
	my @dftotal = ('0') x 3;
	my @ofhg = ('0') x 3;
	my @dfhg = ('0') x 3;
	foreach $gen (@ofgens){
		@buf = split("\t", $gen);
		for($i=0; $i<3; $i++){
			$oftotal[$i] += $buf[$i + 12];
		}
	}
	foreach $gen (@dfgens){
		@buf = split("\t", $gen);
		for($i=0; $i<3; $i++){
			$dftotal[$i] += $buf[$i + 12];
		}
	}
	# 被害部隊数の計算
	my ($flg, $gid) = (0, 0);
	my @ofwari = ('0') x ($#ofgens + 1);
	my @dfwari = ('0') x ($#dfgens + 1);
	my $idx = 0;
	my $amtp = 0;
	for($i=0; $i<3; $i++){
		$amtp = $i + 12;
		$ofhg[$i] = int($oftotal[$i] * $ofper);
		$dfhg[$i] = int($dftotal[$i] * $dfper);
		@ofwari = ('0') x ($#ofgens + 1);
		@dfwari = ('0') x ($#dfgens + 1);
		# 対象武将を決定, 武将別被害数を加算
		for($j=0; $j<$ofhg[$i]; $j++){
			$flg = 0;
			while ($flg == 0){
				$gid = int(rand($#ofgens + 1));
				@buf = split("\t", $ofgens[$gid]);
				if( $buf[$i + 12] > $ofwari[$gid] ){
					$ofwari[$gid]++;
					$flg = 1;
				}
			}
		}
		for($j=0; $j<$dfhg[$i]; $j++){
			$flg = 0;
			while ($flg == 0){
				$gid = int(rand($#dfgens + 1));
				@buf = split("\t", $dfgens[$gid]);
				if( $buf[$i + 12] > $dfwari[$gid] ){
					$dfwari[$gid]++;
					$flg = 1;
				}
			}
		}
		# 武将データの更新
		$idx = 0;
		foreach $gen (@ofgens){
			@buf = split("\t", $gen);
			$buf[$amtp] -= $ofwari[$idx];
			&RenewRecord('dat/chr.cgi', '0', $buf[0], $amtp, \$buf[$amtp]);
			$idx++;
		}
		$idx = 0;
		foreach $gen (@dfgens){
			@buf = split("\t", $gen);
			$buf[$amtp] -= $dfwari[$idx];
			&RenewRecord('dat/chr.cgi', '0', $buf[0], $amtp, \$buf[$amtp]);
			$idx++;
		}
	}

	push @ofhg, @dfhg;
	return @ofhg;

}


# --- RenewLandList
# --- 合戦によって起きた領国の支配移転を反映する
#
# 引数: 攻撃側大名ID,
#       守備側大名ID,
#       対象国ID
# 返値: なし

sub RenewLandList
{
	# 引数の取得
	my ($ofid, $dfid, $sjidx) = @_;

	# 大名レコードの取得
	my @oflord = &ReadRecord('dat/chr.cgi', '0', $ofid);
	my @dflord = &ReadRecord('dat/chr.cgi', '0', $dfid);

	# 攻撃側領国追加
	$oflord[11] .= ",$sjidx";
	$oflord[11] =~ s/^,//;

	# 守備側領国削除
	my @dfland = split(',', $dflord[11]);
	my @loop = @dfland;
	my $cnt = 0;
	foreach $lnd (@loop){
		if($lnd == $sjidx){
			splice(@dfland, $cnt, 1);
			last;
		}
		$cnt++;
	}
	$dflord[11] = join(',', @dfland);

#	$dflord[11] =~ s/,?$sjidx,?/,/;
#	$dflord[11] =~ s/^,//;
#	$dflord[11] =~ s/,$//;

	# 武将データ更新
	&RenewRecord('dat/chr.cgi', '0', $oflord[0], '11', \$oflord[11]);
	&RenewRecord('dat/chr.cgi', '0', $dflord[0], '11', \$dflord[11]);

}


# --- DevelopLand
# --- 領国開発を実行する
#
# 引数: 大名データ配列へのリファレンス
# 返値: 更新後の国データ配列

sub DevelopLand
{
	# 引数の取得
	my $ref = $_[0];
	my @lord = @$ref;

	# 領国リスト
	my @lands = split(",", $lord[11]);
	# 実施対象国選択
	my $idx = $lands[int(rand($#lands + 1))];

	# 国データ取得
	my @tglnd = &ReadRecord('dat/area.cgi','0',$idx);
	my @lnddef = &ReadRecord('dat/area.def.cgi','0',$idx);

	# 上限判定
	if( $tglnd[2] <= ($lnddef[2] * 1.5) ){
		# 石高加算（0.50～7.50の範囲）
		$tglnd[2] += ((int(rand(700)) + 50) / 100);
	}

	return @tglnd;
}


# --- IncreaseForce
# --- 軍備増強を実行する
#
# 引数: 武将データ配列へのリファレンス,
#       戦略進行フラグ（1＝戦略進行時）
# 返値: 更新後の武将データ配列

sub IncreaseForce
{
	# 引数の取得
	my $ref = $_[0];
	my $tactics = $_[1];
	my @lord = @$ref;

	# 兵科選択確率
	my @op = ('15','15','15');
	$op[$lord[8] - 1] += 55;

	# 対象兵科チェック
	my $trg = 0;
	my $cost = 0;
	my $chk = int(rand(100)) + 1;
	if( $chk <= $op[0] ){
		$trg = 12;
		$cost = 2;
	}elsif( $chk <= ($op[0] + $op[1])){
		$trg = 13;
		$cost = 3;
	}else{
		$trg = 14;
		$cost = 5;
	}

	# 石高合計取得
	my $koku = &CalcWealth($lord[7]);
	# 領地なしの場合
	if( $koku == 0 ){ $koku = 20; }

	# 配下武将数取得
	my @filt = ('','','5','','','','',$lord[7],'','','','','','','');
	my @jushin = &FilterRecord('dat/chr.cgi',\@filt);
	$filt[2] = 4;
	my @busho = &FilterRecord('dat/chr.cgi',\@filt);
	my $gencnt = $#jushin + $#busho + 3;

	# 一人当たり石高
	my $kkpergen = $koku / $gencnt;
	# 係数
	my $keisu = ($tactics == 1)?5:20;

	# 兵力加算（(一人当たり石高 / 係数) * (0.70～1.20)）/ 兵科別コスト
	$lord[$trg] += ((((int(rand(50)) + 70) / 100) * ($kkpergen / $keisu)) / $cost);

	return @lord;
}


# --- CheckGameover
# --- 全国統一の成立を判定する
#
# 引数: なし
# 返値: 統一した大名の名前

sub CheckGameover
{
	# 全大名レコード取得
	my @lords = &QueryRecord('dat/chr.cgi', '2', '6');

	my @dat = ();
	my @lands = ();
	foreach $lord (@lords){
		@dat = split("\t", $lord);
		@lands = split(",", $dat[11]);
		if( $#lands >= 18 ){
			return $dat[4] . $dat[5];
		}
	}

	return '';
}


# --- CheckDropout
# --- 出奔の有無を判定し、処理する
#
# 引数: なし
# 返値: なし

sub CheckDropout
{
	# 全ユーザレコード取得
	my @usrs = &ReadFile('dat/users.cgi');

	my @dat = ();
	my @logs = ();
	my $mssg = '';
	my $tm = 0;
	my @chr = ();
	my @lands = ();
	my @lords = ();
	my $id = '';
	my @ldat = ();
	my @allchr = ();
	my $newlist = '';
	my $ms_land = '';
	my $ms_prsn = '';
	my @cdat = ();

	# 全ループ/チェック
	foreach $usr (@usrs){
		# データ配列化
		@dat = split("\t", $usr);
		$tm = $dat[4] + (30 * 24 * 3600);
		if( time() > $tm ){
			# 30日以上経過
			# レコード削除（ユーザデータ）
			&DelRecord('dat/users.cgi','0',$dat[0]);

			# 武将データ取得
			@chr = &ReadRecord('dat/chr.cgi', '0', $dat[3]);
			if( $chr[2] == 6 ){									# 大名のとき
				if( $chr[11] ne '' ){							# 領国ありのとき
					$ms_land = "<p><em>$chr[4]$chr[5]<\/em>の領国は、<br>";
					# 領国一覧・大名一覧
					@lands = split(',', $chr[11]);
					# 全領国ループ
					foreach $land (@lands){
						@lords = &QueryRecord('dat/chr.cgi', '2', '6');
						do{
							$id = int(rand($#lords + 1));
							@ldat = split("\t", $lords[$id]);
						} while ($ldat[0] == $chr[0]);			# 自分以外になるまで
						# レコード更新
						$newlist = $ldat[11] . ",$land";
						&RenewRecord('dat/chr.cgi', '0', $ldat[0], '11', \$newlist);
						@lname = &ReadRecord('dat/area.cgi', '0', $land);
						$ms_land .= "<em>$lname[1]<\/em>が<em>$ldat[4]$ldat[5]<\/em>の、<br>";
					}
					$ms_land .= "それぞれの領国になりました。<\/p>";
				}
				# 配下一覧
				@allchr = &QueryRecord('dat/chr.cgi', '7', $chr[0]);
				if( $#allchr > 0 ){									# 配下あり ※0は自分のみ
					$ms_prsn = "<p>配下の武将たちは、<br>";
					@lords = &QueryRecord('dat/chr.cgi', '2', '6');
					foreach $allc (@allchr){
						@cdat = split("\t", $allc);
						if( $cdat[0] != $chr[0] ){					# 自分は除外
							do{
								$id = int(rand($#lords + 1));
								@ldat = split("\t", $lords[$id]);
							} while ($ldat[0] == $chr[0])			# 自分以外になるまで
							# レコード更新
							&RenewRecord('dat/chr.cgi', '0', $cdat[0], '7', \$ldat[0]);
							$ms_prsn .= "<em>$cdat[4]$cdat[5]<\/em>が<em>$ldat[4]家<\/em>に、<br>";
						}
					}
					$ms_prsn .= "それぞれ移りました。<\/p>";
				}
			}

			# システムメッセージ出力
			$mssg = "<p><em>$dat[1]<\/em>さんの書き込みが30日以上なかったため、<em>$chr[4]$chr[5]<\/em>は出奔し、行方不明となりました。<\/p>" . $ms_land . $ms_prsn;
			@logs = ('','0','1','',$tm,'','','','',$mssg);
			&WriteLog(\@logs);

			# レコード削除（武将データ）
			&DelRecord('dat/chr.cgi','0',$chr[0]);
		}
	}

}


# --- InitGameData
# --- 統一後、ゲームデータを初期化する
#
# 引数: なし
# 返値: なし

sub InitGameData
{
	# データバッファ配列
	my @bufa = ();
	my @bufb = ();
	my @bufc = ();

	# デフォルトデータの読み込み
	@bufa = &ReadFile('dat/area.def.cgi');
	@bufb = &ReadFile('dat/chr.def.cgi');

	# データファイル書き込み
	&WriteFile('dat/area.cgi', \@bufa);
	&WriteFile('dat/chr.cgi', \@bufb);
	&WriteFile('dat/users.cgi', \@bufc);
}

1;

